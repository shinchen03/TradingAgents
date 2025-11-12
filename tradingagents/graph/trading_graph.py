# TradingAgents/graph/trading_graph.py

import os
from pathlib import Path
import json
from datetime import date, datetime
from typing import Dict, Any, Tuple, List, Optional
import time

from langchain_openai import ChatOpenAI
from langchain_anthropic import ChatAnthropic
from langchain_google_genai import ChatGoogleGenerativeAI

from langgraph.prebuilt import ToolNode

from tradingagents.agents import *
from tradingagents.default_config import DEFAULT_CONFIG
from tradingagents.agents.utils.memory import FinancialSituationMemory
from tradingagents.agents.utils.agent_states import (
    AgentState,
    InvestDebateState,
    RiskDebateState,
)
from tradingagents.dataflows.interface import set_config
from tradingagents.utils.debug_logger import debug_logger, DebugContext, log_agent_execution

from .conditional_logic import ConditionalLogic
from .setup import GraphSetup
from .propagation import Propagator
from .reflection import Reflector
from .signal_processing import SignalProcessor


class TradingAgentsGraph:
    """Main class that orchestrates the trading agents framework."""

    def __init__(
        self,
        selected_analysts=["market", "social", "news", "fundamentals"],
        debug=False,
        config: Dict[str, Any] = None,
    ):
        """Initialize the trading agents graph and components.

        Args:
            selected_analysts: List of analyst types to include
            debug: Whether to run in debug mode
            config: Configuration dictionary. If None, uses default config
        """
        with DebugContext("TradingAgentsGraph.__init__", 
                         selected_analysts=selected_analysts, 
                         debug=debug):
            self.debug = debug
            self.config = config or DEFAULT_CONFIG
            
            debug_logger.info("Initializing TradingAgentsGraph", 
                            selected_analysts=selected_analysts,
                            debug_mode=debug,
                            config_keys=list(self.config.keys()))

            # Update the interface's config
            set_config(self.config)

            # Create necessary directories
            os.makedirs(
                os.path.join(self.config["project_dir"], "dataflows/data_cache"),
                exist_ok=True,
            )

            # Initialize LLMs
            debug_logger.info("Initializing LLMs", 
                            provider=self.config["llm_provider"],
                            deep_thinker=self.config["deep_think_llm"],
                            quick_thinker=self.config["quick_think_llm"])
            
            if self.config["llm_provider"].lower() == "openai" or self.config["llm_provider"] == "ollama" or self.config["llm_provider"] == "openrouter":
                self.deep_thinking_llm = ChatOpenAI(model=self.config["deep_think_llm"], base_url=self.config["backend_url"])
                self.quick_thinking_llm = ChatOpenAI(model=self.config["quick_think_llm"], base_url=self.config["backend_url"])
            elif self.config["llm_provider"].lower() == "anthropic":
                self.deep_thinking_llm = ChatAnthropic(model=self.config["deep_think_llm"], base_url=self.config["backend_url"])
                self.quick_thinking_llm = ChatAnthropic(model=self.config["quick_think_llm"], base_url=self.config["backend_url"])
            elif self.config["llm_provider"].lower() == "google":
                self.deep_thinking_llm = ChatGoogleGenerativeAI(model=self.config["deep_think_llm"])
                self.quick_thinking_llm = ChatGoogleGenerativeAI(model=self.config["quick_think_llm"])
            else:
                raise ValueError(f"Unsupported LLM provider: {self.config['llm_provider']}")
            
            debug_logger.info("LLMs initialized successfully")
            
            self.toolkit = Toolkit(config=self.config)
            debug_logger.info("Toolkit initialized")

            # Initialize memories
            debug_logger.info("Initializing memories")
            self.bull_memory = FinancialSituationMemory("bull_memory", self.config)
            self.bear_memory = FinancialSituationMemory("bear_memory", self.config)
            self.trader_memory = FinancialSituationMemory("trader_memory", self.config)
            self.invest_judge_memory = FinancialSituationMemory("invest_judge_memory", self.config)
            self.risk_manager_memory = FinancialSituationMemory("risk_manager_memory", self.config)
            debug_logger.info("Memories initialized successfully")

            # Create tool nodes
            debug_logger.info("Creating tool nodes")
            self.tool_nodes = self._create_tool_nodes()
            debug_logger.info("Tool nodes created", tool_count=len(self.tool_nodes))

            # Initialize components
            debug_logger.info("Initializing graph components")
            self.conditional_logic = ConditionalLogic()
            self.graph_setup = GraphSetup(
                self.quick_thinking_llm,
                self.deep_thinking_llm,
                self.toolkit,
                self.tool_nodes,
                self.bull_memory,
                self.bear_memory,
                self.trader_memory,
                self.invest_judge_memory,
                self.risk_manager_memory,
                self.conditional_logic,
            )

            self.propagator = Propagator()
            self.reflector = Reflector(self.quick_thinking_llm)
            self.signal_processor = SignalProcessor(self.quick_thinking_llm)
            debug_logger.info("Graph components initialized")

            # State tracking
            self.curr_state = None
            self.ticker = None
            self.log_states_dict = {}  # date to full state dict

            # Set up the graph
            debug_logger.info("Setting up graph", selected_analysts=selected_analysts)
            self.graph = self.graph_setup.setup_graph(selected_analysts)
            debug_logger.info("TradingAgentsGraph initialization completed successfully")

    def _create_tool_nodes(self) -> Dict[str, ToolNode]:
        """Create tool nodes for different data sources."""
        return {
            "market": ToolNode(
                [
                    # online tools
                    self.toolkit.get_YFin_data_online,
                    self.toolkit.get_stockstats_indicators_report_online,
                    # offline tools
                    self.toolkit.get_YFin_data,
                    self.toolkit.get_stockstats_indicators_report,
                ]
            ),
            "social": ToolNode(
                [
                    # online tools
                    self.toolkit.get_stock_news_openai,
                    # offline tools
                    self.toolkit.get_reddit_stock_info,
                ]
            ),
            "news": ToolNode(
                [
                    # online tools
                    self.toolkit.get_global_news_openai,
                    self.toolkit.get_google_news,
                    # offline tools
                    self.toolkit.get_finnhub_news,
                    self.toolkit.get_reddit_news,
                ]
            ),
            "fundamentals": ToolNode(
                [
                    # online tools
                    self.toolkit.get_fundamentals_openai,
                    # offline tools
                    self.toolkit.get_finnhub_company_insider_sentiment,
                    self.toolkit.get_finnhub_company_insider_transactions,
                    self.toolkit.get_simfin_balance_sheet,
                    self.toolkit.get_simfin_cashflow,
                    self.toolkit.get_simfin_income_stmt,
                ]
            ),
        }

    @log_agent_execution("TradingAgentsGraph")
    def propagate(self, company_name, trade_date):
        """Run the trading agents graph for a company on a specific date."""
        with DebugContext("TradingAgentsGraph.propagate", 
                         company_name=company_name, 
                         trade_date=trade_date):
            self.ticker = company_name
            
            debug_logger.info("Starting graph propagation", 
                            ticker=company_name, 
                            trade_date=trade_date,
                            debug_mode=self.debug)

            # Initialize state
            debug_logger.info("Creating initial agent state")
            init_agent_state = self.propagator.create_initial_state(
                company_name, trade_date
            )
            args = self.propagator.get_graph_args()
            debug_logger.info("Initial state created", state_keys=list(init_agent_state.keys()))

            start_time = time.time()
            
            if self.debug:
                # Debug mode with tracing
                debug_logger.info("Running in debug mode with tracing")
                trace = []
                chunk_count = 0
                
                for chunk in self.graph.stream(init_agent_state, **args):
                    chunk_count += 1
                    if len(chunk["messages"]) == 0:
                        debug_logger.debug(f"Empty chunk {chunk_count}")
                        pass
                    else:
                        debug_logger.debug(f"Processing chunk {chunk_count}", 
                                        message_count=len(chunk["messages"]))
                        chunk["messages"][-1].pretty_print()
                        trace.append(chunk)

                final_state = trace[-1]
                debug_logger.info("Debug mode execution completed", 
                                total_chunks=chunk_count)
            else:
                # Standard mode without tracing
                debug_logger.info("Running in standard mode")
                final_state = self.graph.invoke(init_agent_state, **args)
                debug_logger.info("Standard mode execution completed")

            execution_time = time.time() - start_time
            debug_logger.log_performance("Graph propagation", execution_time)

            # Store current state for reflection
            self.curr_state = final_state
            debug_logger.info("Current state stored for reflection")

            # Log state
            debug_logger.info("Logging final state")
            self._log_state(trade_date, final_state)

            # Process signal
            debug_logger.info("Processing final trade decision")
            processed_signal = self.process_signal(final_state["final_trade_decision"])
            
            debug_logger.log_decision("Final Trade Decision", 
                                    final_state["final_trade_decision"], 
                                    "Processed by signal processor",
                                    ticker=company_name,
                                    execution_time=execution_time)

            # Return decision and processed signal
            return final_state, processed_signal

    def _log_state(self, trade_date, final_state):
        """Log the final state to a JSON file."""
        with DebugContext("TradingAgentsGraph._log_state", 
                         trade_date=trade_date,
                         ticker=self.ticker):
            debug_logger.info("Logging final state", 
                            trade_date=trade_date,
                            state_keys=list(final_state.keys()))
            
            self.log_states_dict[str(trade_date)] = {
                "company_of_interest": final_state["company_of_interest"],
                "trade_date": final_state["trade_date"],
                "market_report": final_state["market_report"],
                "sentiment_report": final_state["sentiment_report"],
                "news_report": final_state["news_report"],
                "fundamentals_report": final_state["fundamentals_report"],
                "investment_debate_state": {
                    "bull_history": final_state["investment_debate_state"]["bull_history"],
                    "bear_history": final_state["investment_debate_state"]["bear_history"],
                    "history": final_state["investment_debate_state"]["history"],
                    "current_response": final_state["investment_debate_state"][
                        "current_response"
                    ],
                    "judge_decision": final_state["investment_debate_state"][
                        "judge_decision"
                    ],
                },
                "trader_investment_decision": final_state["trader_investment_plan"],
                "risk_debate_state": {
                    "risky_history": final_state["risk_debate_state"]["risky_history"],
                    "safe_history": final_state["risk_debate_state"]["safe_history"],
                    "neutral_history": final_state["risk_debate_state"]["neutral_history"],
                    "history": final_state["risk_debate_state"]["history"],
                    "judge_decision": final_state["risk_debate_state"]["judge_decision"],
                },
                "investment_plan": final_state["investment_plan"],
                "final_trade_decision": final_state["final_trade_decision"],
            }

            # Save to file
            directory = Path(f"eval_results/{self.ticker}/TradingAgentsStrategy_logs/")
            directory.mkdir(parents=True, exist_ok=True)
            
            debug_logger.info("Saving state to file", 
                            directory=str(directory),
                            ticker=self.ticker)

            with open(
                f"eval_results/{self.ticker}/TradingAgentsStrategy_logs/full_states_log_{trade_date}.json",
                "w",
            ) as f:
                json.dump(self.log_states_dict, f, indent=4)
            
            debug_logger.info("State logging completed successfully")

    def reflect_and_remember(self, returns_losses):
        """Reflect on decisions and update memory based on returns."""
        with DebugContext("TradingAgentsGraph.reflect_and_remember", 
                         returns_losses=returns_losses,
                         ticker=self.ticker):
            debug_logger.info("Starting reflection and memory update", 
                            returns_losses=returns_losses)
            
            self.reflector.reflect_bull_researcher(
                self.curr_state, returns_losses, self.bull_memory
            )
            debug_logger.info("Bull researcher reflection completed")
            
            self.reflector.reflect_bear_researcher(
                self.curr_state, returns_losses, self.bear_memory
            )
            debug_logger.info("Bear researcher reflection completed")
            
            self.reflector.reflect_trader(
                self.curr_state, returns_losses, self.trader_memory
            )
            debug_logger.info("Trader reflection completed")
            
            self.reflector.reflect_invest_judge(
                self.curr_state, returns_losses, self.invest_judge_memory
            )
            debug_logger.info("Investment judge reflection completed")
            
            self.reflector.reflect_risk_manager(
                self.curr_state, returns_losses, self.risk_manager_memory
            )
            debug_logger.info("Risk manager reflection completed")
            
            debug_logger.info("All reflections and memory updates completed")

    def process_signal(self, full_signal):
        """Process a signal to extract the core decision."""
        with DebugContext("TradingAgentsGraph.process_signal", 
                         signal_length=len(str(full_signal))):
            debug_logger.info("Processing signal", 
                            signal_preview=str(full_signal)[:100] + "...")
            
            result = self.signal_processor.process_signal(full_signal)
            
            debug_logger.info("Signal processing completed", 
                            result=str(result))
            
            return result
