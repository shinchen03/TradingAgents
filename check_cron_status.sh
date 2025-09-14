#!/bin/bash

# Cron Status Monitoring Script
echo "=== Trading Analysis Cron Status ==="
echo "Current time: $(date)"
echo "Timezone: $(timedatectl | grep 'Time zone')"
echo ""

echo "=== Cron Service Status ==="
sudo systemctl status crond --no-pager -l
echo ""

echo "=== Current Crontab ==="
crontab -l
echo ""

echo "=== Recent Analysis Log (Last 20 lines) ==="
if [ -f "/home/ec2-user/TradingAgents/cron_analysis.log" ]; then
    tail -20 /home/ec2-user/TradingAgents/cron_analysis.log
else
    echo "No analysis log found yet."
fi
echo ""

echo "=== Database Records Count ==="
docker exec -it sm_mysql mysql -u postuser -ppostpass postdb -e "SELECT COUNT(*) as total_analyses FROM raw_data;" 2>/dev/null || echo "Database connection failed"
echo ""

echo "=== Next Scheduled Runs ==="
echo "SPY Analysis: Weekdays at 08:00 JST"
echo "Bitcoin Analysis: Weekdays at 12:00 JST" 
echo "Japanese Market Analysis: Weekdays at 16:00 JST"
