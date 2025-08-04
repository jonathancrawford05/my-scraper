#!/usr/bin/env python3
"""
LinkedIn Scraper Monitor

Monitor scraping performance, compliance, and system health.
"""

import json
import time
import logging
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Any
import argparse

from linkedin_scraper.utils.scraping_utils import ScrapingProfiler


class ScrapingMonitor:
    """Monitor scraping activities and performance."""
    
    def __init__(self, log_file: str = "data/output/scraping_monitor.log"):
        self.log_file = Path(log_file)
        self.stats_file = Path("data/output/scraping_stats.json")
        
        # Ensure directories exist
        self.log_file.parent.mkdir(parents=True, exist_ok=True)
        
        # Setup logging
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(self.log_file),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
        
        # Load existing stats
        self.stats = self._load_stats()
    
    def _load_stats(self) -> Dict[str, Any]:
        """Load existing statistics."""
        if self.stats_file.exists():
            try:
                with open(self.stats_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                self.logger.error(f"Error loading stats: {e}")
        
        # Default stats structure
        return {
            'total_requests': 0,
            'successful_requests': 0,
            'failed_requests': 0,
            'rate_limited_requests': 0,
            'profiles_scraped': 0,
            'start_date': datetime.now().isoformat(),
            'last_updated': datetime.now().isoformat(),
            'daily_stats': {},
            'hourly_stats': {},
            'error_log': [],
            'compliance_checks': {
                'rate_limit_violations': 0,
                'blocked_requests': 0,
                'captcha_encounters': 0
            }
        }
    
    def _save_stats(self):
        """Save statistics to file."""
        self.stats['last_updated'] = datetime.now().isoformat()
        
        try:
            with open(self.stats_file, 'w', encoding='utf-8') as f:
                json.dump(self.stats, f, indent=2, ensure_ascii=False)
        except Exception as e:
            self.logger.error(f"Error saving stats: {e}")
    
    def record_request(self, success: bool, response_time: float = 0, 
                      rate_limited: bool = False, error: str = None):
        """Record a scraping request."""
        now = datetime.now()
        today = now.strftime('%Y-%m-%d')
        hour = now.strftime('%Y-%m-%d %H:00')
        
        # Update total stats
        self.stats['total_requests'] += 1
        
        if success:
            self.stats['successful_requests'] += 1
        else:
            self.stats['failed_requests'] += 1
            if error:
                self.stats['error_log'].append({
                    'timestamp': now.isoformat(),
                    'error': error,
                    'response_time': response_time
                })
        
        if rate_limited:
            self.stats['rate_limited_requests'] += 1
            self.stats['compliance_checks']['rate_limit_violations'] += 1
        
        # Update daily stats
        if today not in self.stats['daily_stats']:
            self.stats['daily_stats'][today] = {
                'requests': 0,
                'successful': 0,
                'failed': 0,
                'rate_limited': 0,
                'avg_response_time': 0,
                'response_times': []
            }
        
        daily = self.stats['daily_stats'][today]
        daily['requests'] += 1
        daily['response_times'].append(response_time)
        daily['avg_response_time'] = sum(daily['response_times']) / len(daily['response_times'])
        
        if success:
            daily['successful'] += 1
        else:
            daily['failed'] += 1
        
        if rate_limited:
            daily['rate_limited'] += 1
        
        # Update hourly stats
        if hour not in self.stats['hourly_stats']:
            self.stats['hourly_stats'][hour] = 0
        self.stats['hourly_stats'][hour] += 1
        
        # Save stats
        self._save_stats()
        
        # Log the request
        status = "SUCCESS" if success else "FAILED"
        self.logger.info(f"Request {status} - Response time: {response_time:.2f}s")
        
        if rate_limited:
            self.logger.warning("Rate limited request detected")
        
        if error:
            self.logger.error(f"Request error: {error}")
    
    def record_profile_scraped(self, profile_url: str):
        """Record a successfully scraped profile."""
        self.stats['profiles_scraped'] += 1
        self.logger.info(f"Profile scraped: {profile_url}")
        self._save_stats()
    
    def check_compliance(self) -> Dict[str, Any]:
        """Check compliance with rate limiting and ethical guidelines."""
        now = datetime.now()
        hour_ago = now - timedelta(hours=1)
        
        # Count requests in the last hour
        recent_requests = 0
        for timestamp_str, count in self.stats['hourly_stats'].items():
            try:
                timestamp = datetime.fromisoformat(timestamp_str.replace(' ', 'T') + ':00')
                if timestamp >= hour_ago:
                    recent_requests += count
            except:
                continue
        
        # Compliance thresholds
        max_requests_per_hour = 120  # 2 per minute
        max_rate_limit_violations = 5
        
        compliance_issues = []
        
        if recent_requests > max_requests_per_hour:
            compliance_issues.append(f"Too many requests in last hour: {recent_requests}")
        
        if self.stats['compliance_checks']['rate_limit_violations'] > max_rate_limit_violations:
            compliance_issues.append(f"Too many rate limit violations: {self.stats['compliance_checks']['rate_limit_violations']}")
        
        # Calculate success rate
        total = self.stats['total_requests']
        success_rate = (self.stats['successful_requests'] / total * 100) if total > 0 else 0
        
        if success_rate < 80:  # Less than 80% success rate
            compliance_issues.append(f"Low success rate: {success_rate:.1f}%")
        
        return {
            'compliant': len(compliance_issues) == 0,
            'issues': compliance_issues,
            'recent_requests_per_hour': recent_requests,
            'success_rate': success_rate,
            'total_requests': total
        }
    
    def get_performance_summary(self) -> Dict[str, Any]:
        """Get performance summary."""
        total = self.stats['total_requests']
        
        if total == 0:
            return {'message': 'No requests recorded yet'}
        
        success_rate = (self.stats['successful_requests'] / total) * 100
        
        # Calculate average response time from recent daily stats
        recent_response_times = []
        for daily_stats in list(self.stats['daily_stats'].values())[-7:]:  # Last 7 days
            recent_response_times.extend(daily_stats.get('response_times', []))
        
        avg_response_time = sum(recent_response_times) / len(recent_response_times) if recent_response_times else 0
        
        return {
            'total_requests': total,
            'success_rate': round(success_rate, 2),
            'profiles_scraped': self.stats['profiles_scraped'],
            'avg_response_time': round(avg_response_time, 2),
            'rate_limited_count': self.stats['rate_limited_requests'],
            'last_updated': self.stats['last_updated'],
            'uptime_days': self._calculate_uptime_days()
        }
    
    def _calculate_uptime_days(self) -> int:
        """Calculate days since monitoring started."""
        try:
            start_date = datetime.fromisoformat(self.stats['start_date'])
            return (datetime.now() - start_date).days
        except:
            return 0
    
    def generate_report(self) -> str:
        """Generate a comprehensive monitoring report."""
        compliance = self.check_compliance()
        performance = self.get_performance_summary()
        
        report = f"""
LinkedIn Scraper Monitoring Report
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
{'=' * 50}

PERFORMANCE SUMMARY:
  Total Requests: {performance.get('total_requests', 0)}
  Profiles Scraped: {performance.get('profiles_scraped', 0)}
  Success Rate: {performance.get('success_rate', 0):.1f}%
  Avg Response Time: {performance.get('avg_response_time', 0):.2f}s
  Monitoring Uptime: {performance.get('uptime_days', 0)} days

COMPLIANCE STATUS:
  Status: {'✅ COMPLIANT' if compliance['compliant'] else '❌ NON-COMPLIANT'}
  Recent Requests/Hour: {compliance['recent_requests_per_hour']}
  Rate Limit Violations: {self.stats['compliance_checks']['rate_limit_violations']}
"""
        
        if compliance['issues']:
            report += "\n  ISSUES:\n"
            for issue in compliance['issues']:
                report += f"    - {issue}\n"
        
        # Add daily breakdown for last 7 days
        report += "\nDAILY BREAKDOWN (Last 7 days):\n"
        recent_days = sorted(self.stats['daily_stats'].keys())[-7:]
        
        for day in recent_days:
            daily = self.stats['daily_stats'][day]
            report += f"  {day}: {daily['requests']} requests, {daily['successful']} success, "
            report += f"{daily['avg_response_time']:.2f}s avg\n"
        
        # Recent errors
        recent_errors = self.stats['error_log'][-5:]  # Last 5 errors
        if recent_errors:
            report += "\nRECENT ERRORS:\n"
            for error in recent_errors:
                report += f"  {error['timestamp']}: {error['error']}\n"
        
        return report
    
    def cleanup_old_data(self, days_to_keep: int = 30):
        """Clean up old monitoring data."""
        cutoff_date = datetime.now() - timedelta(days=days_to_keep)
        cutoff_str = cutoff_date.strftime('%Y-%m-%d')
        
        # Clean daily stats
        old_days = [day for day in self.stats['daily_stats'].keys() if day < cutoff_str]
        for day in old_days:
            del self.stats['daily_stats'][day]
        
        # Clean hourly stats
        cutoff_hour = cutoff_date.strftime('%Y-%m-%d %H:00')
        old_hours = [hour for hour in self.stats['hourly_stats'].keys() if hour < cutoff_hour]
        for hour in old_hours:
            del self.stats['hourly_stats'][hour]
        
        # Clean error log
        self.stats['error_log'] = [
            error for error in self.stats['error_log']
            if datetime.fromisoformat(error['timestamp']) >= cutoff_date
        ]
        
        self._save_stats()
        self.logger.info(f"Cleaned up data older than {days_to_keep} days")


def main():
    """CLI for monitoring."""
    parser = argparse.ArgumentParser(description="LinkedIn Scraper Monitor")
    parser.add_argument('--report', action='store_true', help='Generate monitoring report')
    parser.add_argument('--cleanup', type=int, metavar='DAYS', help='Clean up data older than DAYS')
    parser.add_argument('--watch', action='store_true', help='Watch log file for real-time monitoring')
    
    args = parser.parse_args()
    
    monitor = ScrapingMonitor()
    
    if args.report:
        print(monitor.generate_report())
    
    elif args.cleanup:
        monitor.cleanup_old_data(args.cleanup)
        print(f"Cleaned up data older than {args.cleanup} days")
    
    elif args.watch:
        print("Watching for scraping activity... (Press Ctrl+C to stop)")
        try:
            # Simple file watching - in production, use watchdog library
            last_size = 0
            while True:
                try:
                    current_size = monitor.log_file.stat().st_size
                    if current_size > last_size:
                        # New log entries
                        with open(monitor.log_file, 'r') as f:
                            f.seek(last_size)
                            new_content = f.read()
                            if new_content.strip():
                                print(new_content.strip())
                        last_size = current_size
                except FileNotFoundError:
                    pass
                
                time.sleep(1)
        except KeyboardInterrupt:
            print("\nMonitoring stopped")
    
    else:
        # Default: show current status
        performance = monitor.get_performance_summary()
        compliance = monitor.check_compliance()
        
        print("LinkedIn Scraper Status:")
        print(f"  Profiles Scraped: {performance.get('profiles_scraped', 0)}")
        print(f"  Success Rate: {performance.get('success_rate', 0):.1f}%")
        print(f"  Compliance: {'✅ OK' if compliance['compliant'] else '❌ Issues'}")
        
        if not compliance['compliant']:
            for issue in compliance['issues']:
                print(f"    - {issue}")


if __name__ == "__main__":
    main()
