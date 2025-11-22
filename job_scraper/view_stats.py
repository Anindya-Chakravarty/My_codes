"""
Utility script to view application statistics and history
"""
import sys
from pathlib import Path
from database import JobDatabase
import config


def print_separator(char="=", length=80):
    """Print a separator line"""
    print(char * length)


def view_statistics():
    """Display application statistics"""
    print_separator()
    print("LinkedIn Auto Apply Bot - Application Statistics")
    print_separator()

    # Check if database exists
    if not Path(config.DATABASE_FILE).exists():
        print("\nNo database found. Run the bot first to create applications.")
        return

    db = JobDatabase(config.DATABASE_FILE)

    # Overall statistics
    print("\n📊 OVERALL STATISTICS (Last 30 days)")
    print_separator("-")
    stats_30 = db.get_application_stats(days=30)
    print(f"Total Applications: {stats_30['total']}")
    print(f"Successful: {stats_30['successful']}")
    print(f"Failed: {stats_30['failed']}")
    if stats_30['total'] > 0:
        success_rate = (stats_30['successful'] / stats_30['total']) * 100
        print(f"Success Rate: {success_rate:.1f}%")

    # Weekly statistics
    print("\n📅 WEEKLY STATISTICS (Last 7 days)")
    print_separator("-")
    stats_7 = db.get_application_stats(days=7)
    print(f"Total Applications: {stats_7['total']}")
    print(f"Successful: {stats_7['successful']}")
    print(f"Failed: {stats_7['failed']}")
    if stats_7['total'] > 0:
        success_rate = (stats_7['successful'] / stats_7['total']) * 100
        print(f"Success Rate: {success_rate:.1f}%")

    # Recent applications
    print("\n📝 RECENT APPLICATIONS (Last 20)")
    print_separator("-")
    applications = db.get_all_applications(limit=20)

    if not applications:
        print("No applications found.")
    else:
        print(f"{'#':<4} {'Job Title':<30} {'Company':<25} {'Status':<15} {'Date':<20}")
        print_separator("-")
        for idx, app in enumerate(applications, 1):
            job_title = app[0][:28] + ".." if len(app[0]) > 30 else app[0]
            company = app[1][:23] + ".." if len(app[1]) > 25 else app[1]
            location = app[2]
            applied_date = app[3][:19]  # Remove milliseconds
            status = app[4]

            # Status emoji
            status_emoji = {
                'applied': '✅',
                'failed': '❌',
                'pending_review': '⏳'
            }.get(status, '❓')

            print(f"{idx:<4} {job_title:<30} {company:<25} {status_emoji} {status:<13} {applied_date:<20}")

    print_separator()


def view_applications_by_company():
    """View applications grouped by company"""
    if not Path(config.DATABASE_FILE).exists():
        print("\nNo database found. Run the bot first to create applications.")
        return

    db = JobDatabase(config.DATABASE_FILE)

    print("\n🏢 APPLICATIONS BY COMPANY")
    print_separator("-")

    import sqlite3
    conn = sqlite3.connect(config.DATABASE_FILE)
    cursor = conn.cursor()

    cursor.execute('''
        SELECT company_name, COUNT(*) as application_count,
               GROUP_CONCAT(job_title, ', ') as positions
        FROM applied_jobs
        GROUP BY company_name
        ORDER BY application_count DESC
        LIMIT 20
    ''')

    results = cursor.fetchall()
    conn.close()

    if not results:
        print("No applications found.")
    else:
        print(f"{'Company':<30} {'Applications':<15} {'Positions':<40}")
        print_separator("-")
        for company, count, positions in results:
            company_name = company[:28] + ".." if len(company) > 30 else company
            positions_str = positions[:38] + ".." if len(positions) > 40 else positions
            print(f"{company_name:<30} {count:<15} {positions_str:<40}")

    print_separator()


def export_to_csv():
    """Export applications to CSV file"""
    if not Path(config.DATABASE_FILE).exists():
        print("\nNo database found. Run the bot first to create applications.")
        return

    import sqlite3
    import csv

    conn = sqlite3.connect(config.DATABASE_FILE)
    cursor = conn.cursor()

    cursor.execute('''
        SELECT job_title, company_name, location, job_url, applied_date,
               application_status, keywords_matched
        FROM applied_jobs
        ORDER BY applied_date DESC
    ''')

    results = cursor.fetchall()
    conn.close()

    if not results:
        print("No applications to export.")
        return

    # Export to CSV
    output_file = "job_scraper/linkedin_applications.csv"
    with open(output_file, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(['Job Title', 'Company', 'Location', 'URL', 'Applied Date', 'Status', 'Keywords Matched'])
        writer.writerows(results)

    print(f"\n✅ Exported {len(results)} applications to: {output_file}")
    print_separator()


def main_menu():
    """Display interactive menu"""
    while True:
        print("\n" + "="*80)
        print("LinkedIn Auto Apply Bot - Statistics Viewer")
        print("="*80)
        print("\nChoose an option:")
        print("1. View Application Statistics")
        print("2. View Applications by Company")
        print("3. Export to CSV")
        print("4. Exit")
        print_separator("-")

        choice = input("\nEnter your choice (1-4): ").strip()

        if choice == "1":
            view_statistics()
        elif choice == "2":
            view_applications_by_company()
        elif choice == "3":
            export_to_csv()
        elif choice == "4":
            print("\nGoodbye!")
            break
        else:
            print("\n❌ Invalid choice. Please enter 1-4.")


if __name__ == "__main__":
    # If command line arguments provided, run specific function
    if len(sys.argv) > 1:
        if sys.argv[1] == "--stats":
            view_statistics()
        elif sys.argv[1] == "--companies":
            view_applications_by_company()
        elif sys.argv[1] == "--export":
            export_to_csv()
        else:
            print("Usage: python view_stats.py [--stats|--companies|--export]")
    else:
        # Otherwise show interactive menu
        main_menu()
