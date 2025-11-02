"""
Main application to run the Outlook Email Dashboard
"""

import sys
from outlook_reader import OutlookReader
from html_generator import HTMLGenerator
import config


def main():
    """Main application function"""
    print("=" * 60)
    print("📧 OUTLOOK EMAIL DASHBOARD")
    print("=" * 60)
    print()
    
    # Initialize modules
    reader = OutlookReader()
    generator = HTMLGenerator()
    
    # Connect to Outlook
    print("🔌 Connecting to Outlook...")
    if not reader.connect():
        print("❌ Failed to connect to Outlook")
        print("   Make sure Outlook is installed and you're logged in")
        return 1
    
    print("✅ Connected to Outlook")
    print()
    
    try:
        # Read inbox statistics
        print("📊 Reading inbox statistics...")
        inbox_stats = reader.get_inbox_stats()
        print(f"   Total emails: {inbox_stats['total_emails']}")
        print(f"   Unread: {inbox_stats['total_unread']}")
        print(f"   Read: {inbox_stats['total_read']}")
        print()
        
        # Read unread emails
        print("📧 Reading unread emails...")
        unread_data = reader.read_unread_emails()
        print(f"   Total unread: {unread_data['unread_count']}")
        print(f"   From supervisor: {len(unread_data['important_emails'])}")
        print(f"   Other unread: {len(unread_data['other_emails'])}")
        print()
        
        # Read latest emails
        print("📨 Reading latest emails...")
        latest_emails = reader.read_latest_emails()
        print(f"   Retrieved {len(latest_emails)} recent emails")
        print()
        
        # Generate HTML
        print("🎨 Generating HTML dashboard...")
        html_content = generator.generate_dashboard(
            unread_data=unread_data,
            latest_emails=latest_emails,
            inbox_stats=inbox_stats
        )
        
        # Save to file
        print(f"💾 Saving to {config.OUTPUT_HTML_FILE}...")
        if generator.save_to_file(html_content):
            print("✅ Success!")
            print()
            print("=" * 60)
            print(f"📂 Dashboard saved to: {config.OUTPUT_HTML_FILE}")
            print("   Double-click the file to open it in your browser")
            print()
            
            if config.ENABLE_AUTO_REFRESH and config.AUTO_REFRESH_INTERVAL > 0:
                minutes = config.AUTO_REFRESH_INTERVAL // 60
                print(f"🔄 Auto-refresh enabled: Every {minutes} minute(s)")
                print("   The page will automatically reload and show updated data")
                print()
            
            if config.ENABLE_SEARCH:
                print("🔍 Search enabled: Use the search box to filter emails")
            
            if config.ENABLE_DATE_FILTER:
                print("📅 Date filter enabled: Filter emails by date range")
            
            print("=" * 60)
            return 0
        else:
            print("❌ Failed to save HTML file")
            return 1
            
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return 1
    finally:
        print()
        print("🔌 Disconnecting from Outlook...")
        reader.disconnect()
        print("✅ Done")


if __name__ == "__main__":
    sys.exit(main())
