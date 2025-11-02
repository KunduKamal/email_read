"""
HTML Generator Module
Handles generation of the HTML dashboard with advanced features
"""

from datetime import datetime
import html
from typing import Dict, List
import config


class HTMLGenerator:
    """Class to generate HTML email dashboard"""
    
    def __init__(self):
        """Initialize HTML generator"""
        self.timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    def generate_dashboard(self, unread_data: Dict, latest_emails: List[Dict], 
                          inbox_stats: Dict = None) -> str:
        """
        Generate complete HTML dashboard
        
        Args:
            unread_data: Dictionary with unread email data
            latest_emails: List of latest emails
            inbox_stats: Overall inbox statistics
            
        Returns:
            Complete HTML string
        """
        html_content = self._generate_head()
        html_content += self._generate_header(inbox_stats)
        html_content += self._generate_stats_section(unread_data)
        html_content += self._generate_controls_section()
        html_content += self._generate_important_section(unread_data['important_emails'])
        html_content += self._generate_other_unread_section(unread_data['other_emails'])
        html_content += self._generate_latest_section(latest_emails)
        html_content += self._generate_footer()
        html_content += self._generate_scripts()
        
        return html_content
    
    def _generate_head(self) -> str:
        """Generate HTML head section with styles"""
        auto_refresh_meta = ""
        if config.ENABLE_AUTO_REFRESH and config.AUTO_REFRESH_INTERVAL > 0:
            auto_refresh_meta = f'<meta http-equiv="refresh" content="{config.AUTO_REFRESH_INTERVAL}">'
        
        return f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Outlook Email Dashboard</title>
    {auto_refresh_meta}
    <style>
        :root {{
            --color-background: #fcfcf9;
            --color-surface: #fffffd;
            --color-text: #13343b;
            --color-text-secondary: #626c71;
            --color-primary: #21808d;
            --color-primary-hover: #1d747f;
            --color-border: rgba(94, 82, 64, 0.2);
            --color-important: #c0152f;
            --color-unread: #21808d;
            --color-success: #21808d;
        }}

        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}

        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background-color: var(--color-background);
            color: var(--color-text);
            padding: 20px;
            line-height: 1.6;
        }}

        .container {{
            max-width: 1200px;
            margin: 0 auto;
        }}

        header {{
            background: var(--color-surface);
            padding: 24px;
            border-radius: 12px;
            border: 1px solid var(--color-border);
            margin-bottom: 24px;
            box-shadow: 0 1px 3px rgba(0, 0, 0, 0.04);
        }}

        h1 {{
            color: var(--color-text);
            font-size: 28px;
            margin-bottom: 8px;
        }}

        .timestamp {{
            color: var(--color-text-secondary);
            font-size: 14px;
        }}

        .stats {{
            background: var(--color-surface);
            padding: 16px 24px;
            border-radius: 12px;
            border: 1px solid var(--color-border);
            margin-bottom: 24px;
            display: flex;
            gap: 32px;
            align-items: center;
            flex-wrap: wrap;
        }}

        .stat-item {{
            display: flex;
            flex-direction: column;
        }}

        .stat-label {{
            font-size: 12px;
            color: var(--color-text-secondary);
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }}

        .stat-value {{
            font-size: 24px;
            font-weight: 600;
            color: var(--color-primary);
        }}

        .controls {{
            background: var(--color-surface);
            padding: 20px 24px;
            border-radius: 12px;
            border: 1px solid var(--color-border);
            margin-bottom: 24px;
        }}

        .controls-row {{
            display: flex;
            gap: 16px;
            align-items: center;
            flex-wrap: wrap;
            margin-bottom: 12px;
        }}

        .controls-row:last-child {{
            margin-bottom: 0;
        }}

        .search-box {{
            flex: 1;
            min-width: 250px;
            padding: 10px 16px;
            border: 1px solid var(--color-border);
            border-radius: 8px;
            font-size: 14px;
            background: var(--color-background);
            color: var(--color-text);
        }}

        .search-box:focus {{
            outline: 2px solid var(--color-primary);
            border-color: var(--color-primary);
        }}

        .date-filter {{
            display: flex;
            gap: 12px;
            align-items: center;
            flex-wrap: wrap;
        }}

        .date-filter label {{
            font-size: 13px;
            color: var(--color-text-secondary);
            font-weight: 500;
        }}

        .date-filter input[type="date"] {{
            padding: 8px 12px;
            border: 1px solid var(--color-border);
            border-radius: 8px;
            font-size: 13px;
            background: var(--color-background);
            color: var(--color-text);
        }}

        .btn {{
            padding: 8px 16px;
            border: none;
            border-radius: 8px;
            font-size: 14px;
            font-weight: 500;
            cursor: pointer;
            transition: all 0.2s;
        }}

        .btn-primary {{
            background: var(--color-primary);
            color: white;
        }}

        .btn-primary:hover {{
            background: var(--color-primary-hover);
        }}

        .btn-secondary {{
            background: rgba(94, 82, 64, 0.12);
            color: var(--color-text);
        }}

        .btn-secondary:hover {{
            background: rgba(94, 82, 64, 0.2);
        }}

        .refresh-status {{
            font-size: 12px;
            color: var(--color-text-secondary);
            display: flex;
            align-items: center;
            gap: 8px;
        }}

        .refresh-dot {{
            width: 8px;
            height: 8px;
            border-radius: 50%;
            background: var(--color-success);
            animation: pulse 2s infinite;
        }}

        @keyframes pulse {{
            0%, 100% {{ opacity: 1; }}
            50% {{ opacity: 0.5; }}
        }}

        .section {{
            background: var(--color-surface);
            padding: 24px;
            border-radius: 12px;
            border: 1px solid var(--color-border);
            margin-bottom: 24px;
        }}

        .section-title {{
            font-size: 18px;
            font-weight: 600;
            margin-bottom: 16px;
            padding-bottom: 12px;
            border-bottom: 2px solid var(--color-border);
            display: flex;
            justify-content: space-between;
            align-items: center;
        }}

        .section-count {{
            font-size: 14px;
            font-weight: 500;
            color: var(--color-text-secondary);
        }}

        .section-title.important {{
            color: var(--color-important);
            border-bottom-color: var(--color-important);
        }}

        .section-title.unread {{
            color: var(--color-unread);
            border-bottom-color: var(--color-unread);
        }}

        .email-card {{
            background: var(--color-background);
            border: 1px solid var(--color-border);
            border-radius: 8px;
            padding: 16px;
            margin-bottom: 12px;
            transition: box-shadow 0.2s;
        }}

        .email-card:hover {{
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
        }}

        .email-card.important {{
            border-left: 4px solid var(--color-important);
            background: rgba(192, 21, 47, 0.02);
        }}

        .email-card.unread {{
            border-left: 4px solid var(--color-unread);
        }}

        .email-card.hidden {{
            display: none;
        }}

        .email-header {{
            display: flex;
            justify-content: space-between;
            align-items: start;
            margin-bottom: 8px;
        }}

        .sender-info {{
            flex: 1;
        }}

        .sender-name {{
            font-weight: 600;
            color: var(--color-text);
            font-size: 15px;
        }}

        .sender-email {{
            color: var(--color-text-secondary);
            font-size: 13px;
        }}

        .email-time {{
            color: var(--color-text-secondary);
            font-size: 12px;
            white-space: nowrap;
        }}

        .email-subject {{
            font-size: 14px;
            color: var(--color-text);
            margin-top: 8px;
            font-weight: 500;
        }}

        .badge {{
            display: inline-block;
            padding: 4px 10px;
            border-radius: 12px;
            font-size: 11px;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }}

        .badge.unread {{
            background: rgba(33, 128, 141, 0.15);
            color: var(--color-unread);
        }}

        .badge.important {{
            background: rgba(192, 21, 47, 0.15);
            color: var(--color-important);
        }}

        .no-emails {{
            color: var(--color-text-secondary);
            font-style: italic;
            text-align: center;
            padding: 24px;
        }}

        .no-results {{
            color: var(--color-text-secondary);
            font-style: italic;
            text-align: center;
            padding: 24px;
            display: none;
        }}

        footer {{
            text-align: center;
            padding: 24px;
            color: var(--color-text-secondary);
            font-size: 13px;
        }}

        @media (prefers-color-scheme: dark) {{
            :root {{
                --color-background: #1f2121;
                --color-surface: #262828;
                --color-text: #f5f5f5;
                --color-text-secondary: rgba(167, 169, 169, 0.7);
                --color-primary: #32b8c6;
                --color-primary-hover: #2da4b2;
                --color-border: rgba(119, 124, 124, 0.3);
                --color-important: #ff5459;
                --color-unread: #32b8c6;
            }}

            .email-card {{
                background: var(--color-background);
            }}

            .email-card.important {{
                background: rgba(255, 84, 89, 0.05);
            }}
        }}

        @media (max-width: 768px) {{
            .stats {{
                flex-direction: column;
                gap: 16px;
                align-items: flex-start;
            }}

            .email-header {{
                flex-direction: column;
                gap: 8px;
            }}

            .controls-row {{
                flex-direction: column;
                align-items: stretch;
            }}

            .date-filter {{
                flex-direction: column;
                align-items: flex-start;
            }}
        }}
    </style>
</head>
<body>
    <div class="container">
"""
    
    def _generate_header(self, inbox_stats: Dict = None) -> str:
        """Generate header section"""
        refresh_info = ""
        if config.ENABLE_AUTO_REFRESH and config.AUTO_REFRESH_INTERVAL > 0:
            minutes = config.AUTO_REFRESH_INTERVAL // 60
            refresh_info = f" • Auto-refresh every {minutes} min"
        
        return f"""        <header>
            <h1>📧 Outlook Email Dashboard</h1>
            <p class="timestamp">Last updated: {html.escape(self.timestamp)}{refresh_info}</p>
        </header>
"""
    
    def _generate_stats_section(self, unread_data: Dict) -> str:
        """Generate statistics section"""
        return f"""        <div class="stats">
            <div class="stat-item">
                <span class="stat-label">Total Unread</span>
                <span class="stat-value">{unread_data['unread_count']}</span>
            </div>
            <div class="stat-item">
                <span class="stat-label">From Supervisor</span>
                <span class="stat-value">{len(unread_data['important_emails'])}</span>
            </div>
            <div class="stat-item">
                <span class="stat-label">Other Unread</span>
                <span class="stat-value">{len(unread_data['other_emails'])}</span>
            </div>
        </div>
"""
    
    def _generate_controls_section(self) -> str:
        """Generate search and filter controls"""
        if not config.ENABLE_SEARCH and not config.ENABLE_DATE_FILTER:
            return ""
        
        search_box = ""
        if config.ENABLE_SEARCH:
            search_box = '''            <div class="controls-row">
                <input type="text" id="searchBox" class="search-box" placeholder="🔍 Search by sender name, email, or subject...">
                <button class="btn btn-secondary" onclick="clearSearch()">Clear</button>
            </div>
'''
        
        date_filter = ""
        if config.ENABLE_DATE_FILTER:
            today = datetime.now().strftime("%Y-%m-%d")
            date_filter = f'''            <div class="controls-row">
                <div class="date-filter">
                    <label>From:</label>
                    <input type="date" id="dateFrom" max="{today}">
                    <label>To:</label>
                    <input type="date" id="dateTo" max="{today}" value="{today}">
                    <button class="btn btn-primary" onclick="applyDateFilter()">Apply Filter</button>
                    <button class="btn btn-secondary" onclick="clearDateFilter()">Clear</button>
                </div>
            </div>
'''
        
        refresh_status = ""
        if config.ENABLE_AUTO_REFRESH and config.AUTO_REFRESH_INTERVAL > 0:
            refresh_status = '''            <div class="refresh-status">
                <span class="refresh-dot"></span>
                <span>Auto-refresh enabled</span>
            </div>
'''
        
        return f"""        <div class="controls">
{search_box}{date_filter}{refresh_status}        </div>
"""
    
    def _generate_important_section(self, important_emails: List[Dict]) -> str:
        """Generate important emails section"""
        html_content = f"""        <div class="section">
            <h2 class="section-title important">
                <span>🚨 Important: Unread from Supervisor</span>
                <span class="section-count" id="importantCount">{len(important_emails)} emails</span>
            </h2>
            <div class="no-results" id="importantNoResults">No emails match your search/filter</div>
"""
        
        if len(important_emails) == 0:
            html_content += '            <p class="no-emails">No unread emails from supervisor.</p>\n'
        else:
            for email in important_emails:
                html_content += self._generate_email_card(email, is_important=True)
        
        html_content += "        </div>\n"
        return html_content
    
    def _generate_other_unread_section(self, other_emails: List[Dict]) -> str:
        """Generate other unread emails section"""
        html_content = f"""        <div class="section">
            <h2 class="section-title unread">
                <span>📬 Other Unread Emails</span>
                <span class="section-count" id="otherUnreadCount">{len(other_emails)} emails</span>
            </h2>
            <div class="no-results" id="otherUnreadNoResults">No emails match your search/filter</div>
"""
        
        if len(other_emails) == 0:
            html_content += '            <p class="no-emails">No other unread emails.</p>\n'
        else:
            for email in other_emails:
                html_content += self._generate_email_card(email, is_unread=True)
        
        html_content += "        </div>\n"
        return html_content
    
    def _generate_latest_section(self, latest_emails: List[Dict]) -> str:
        """Generate latest emails section"""
        html_content = f"""        <div class="section">
            <h2 class="section-title">
                <span>📨 Latest Emails (All)</span>
                <span class="section-count" id="latestCount">{len(latest_emails)} emails</span>
            </h2>
            <div class="no-results" id="latestNoResults">No emails match your search/filter</div>
"""
        
        if len(latest_emails) == 0:
            html_content += '            <p class="no-emails">No emails found.</p>\n'
        else:
            for email in latest_emails:
                is_unread = email.get('is_unread', False)
                html_content += self._generate_email_card(email, is_unread=is_unread)
        
        html_content += "        </div>\n"
        return html_content
    
    def _generate_email_card(self, email: Dict, is_important: bool = False, is_unread: bool = False) -> str:
        """Generate individual email card HTML"""
        card_class = "important" if is_important else ("unread" if is_unread else "")
        badge_html = ""
        
        if is_important:
            badge_html = '<span class="badge important">Important</span>'
        elif is_unread:
            badge_html = '<span class="badge unread">Unread</span>'
        
        sender_name = html.escape(email['sender_name'])
        sender_email = html.escape(email['sender_email'])
        subject = html.escape(email['subject'])
        received_time = html.escape(str(email['received_time']))
        
        # Format date for data attribute
        date_attr = ""
        try:
            if isinstance(email['received_time'], datetime):
                date_attr = f'data-date="{email["received_time"].strftime("%Y-%m-%d")}"'
            else:
                # Try to parse if it's a string
                date_obj = datetime.strptime(str(email['received_time']).split('.')[0], "%Y-%m-%d %H:%M:%S")
                date_attr = f'data-date="{date_obj.strftime("%Y-%m-%d")}"'
        except:
            pass
        
        return f'''            <div class="email-card {card_class}" data-sender="{sender_name.lower()}" data-email="{sender_email.lower()}" data-subject="{subject.lower()}" {date_attr}>
                <div class="email-header">
                    <div class="sender-info">
                        <div class="sender-name">{sender_name} {badge_html}</div>
                        <div class="sender-email">{sender_email}</div>
                    </div>
                    <div class="email-time">{received_time}</div>
                </div>
                <div class="email-subject">{subject}</div>
            </div>
'''
    
    def _generate_footer(self) -> str:
        """Generate footer section"""
        return """        <footer>
            <p>Generated by Outlook Email Dashboard • Python + HTML</p>
        </footer>
    </div>
"""
    
    def _generate_scripts(self) -> str:
        """Generate JavaScript for interactivity"""
        if not config.ENABLE_SEARCH and not config.ENABLE_DATE_FILTER:
            return """</body>
</html>"""
        
        return """    <script>
        // Search functionality
        function performSearch() {
            const searchTerm = document.getElementById('searchBox').value.toLowerCase();
            const emailCards = document.querySelectorAll('.email-card');
            
            let importantVisible = 0;
            let otherUnreadVisible = 0;
            let latestVisible = 0;
            
            emailCards.forEach(card => {
                const sender = card.dataset.sender || '';
                const email = card.dataset.email || '';
                const subject = card.dataset.subject || '';
                
                const matches = sender.includes(searchTerm) || 
                               email.includes(searchTerm) || 
                               subject.includes(searchTerm);
                
                if (matches || searchTerm === '') {
                    card.classList.remove('hidden');
                    
                    // Count visible cards per section
                    if (card.classList.contains('important')) importantVisible++;
                    else if (card.parentElement.parentElement.querySelector('#otherUnreadCount')) otherUnreadVisible++;
                    else if (card.parentElement.parentElement.querySelector('#latestCount')) latestVisible++;
                } else {
                    card.classList.add('hidden');
                }
            });
            
            // Update counts and show/hide "no results" messages
            updateSectionCounts(importantVisible, otherUnreadVisible, latestVisible);
        }
        
        function clearSearch() {
            document.getElementById('searchBox').value = '';
            performSearch();
        }
        
        // Date filter functionality
        function applyDateFilter() {
            const dateFrom = document.getElementById('dateFrom').value;
            const dateTo = document.getElementById('dateTo').value;
            
            if (!dateFrom || !dateTo) {
                alert('Please select both start and end dates');
                return;
            }
            
            const emailCards = document.querySelectorAll('.email-card');
            
            let importantVisible = 0;
            let otherUnreadVisible = 0;
            let latestVisible = 0;
            
            emailCards.forEach(card => {
                const cardDate = card.dataset.date;
                
                if (!cardDate) {
                    card.classList.remove('hidden');
                    return;
                }
                
                const matches = cardDate >= dateFrom && cardDate <= dateTo;
                
                if (matches) {
                    card.classList.remove('hidden');
                    
                    if (card.classList.contains('important')) importantVisible++;
                    else if (card.parentElement.parentElement.querySelector('#otherUnreadCount')) otherUnreadVisible++;
                    else if (card.parentElement.parentElement.querySelector('#latestCount')) latestVisible++;
                } else {
                    card.classList.add('hidden');
                }
            });
            
            updateSectionCounts(importantVisible, otherUnreadVisible, latestVisible);
        }
        
        function clearDateFilter() {
            document.getElementById('dateFrom').value = '';
            const today = new Date().toISOString().split('T')[0];
            document.getElementById('dateTo').value = today;
            
            const emailCards = document.querySelectorAll('.email-card');
            emailCards.forEach(card => card.classList.remove('hidden'));
            
            // Reset counts
            const totalImportant = document.querySelectorAll('.email-card.important').length;
            const totalOtherUnread = document.querySelectorAll('.section')[1].querySelectorAll('.email-card').length;
            const totalLatest = document.querySelectorAll('.section')[2].querySelectorAll('.email-card').length;
            
            updateSectionCounts(totalImportant, totalOtherUnread, totalLatest);
        }
        
        function updateSectionCounts(importantVisible, otherUnreadVisible, latestVisible) {
            // Update Important section
            const importantCount = document.getElementById('importantCount');
            const importantNoResults = document.getElementById('importantNoResults');
            if (importantCount) {
                importantCount.textContent = importantVisible + ' emails';
                if (importantNoResults) {
                    importantNoResults.style.display = importantVisible === 0 ? 'block' : 'none';
                }
            }
            
            // Update Other Unread section
            const otherUnreadCount = document.getElementById('otherUnreadCount');
            const otherUnreadNoResults = document.getElementById('otherUnreadNoResults');
            if (otherUnreadCount) {
                otherUnreadCount.textContent = otherUnreadVisible + ' emails';
                if (otherUnreadNoResults) {
                    otherUnreadNoResults.style.display = otherUnreadVisible === 0 ? 'block' : 'none';
                }
            }
            
            // Update Latest section
            const latestCount = document.getElementById('latestCount');
            const latestNoResults = document.getElementById('latestNoResults');
            if (latestCount) {
                latestCount.textContent = latestVisible + ' emails';
                if (latestNoResults) {
                    latestNoResults.style.display = latestVisible === 0 ? 'block' : 'none';
                }
            }
        }
        
        // Add event listener for search box
        if (document.getElementById('searchBox')) {
            document.getElementById('searchBox').addEventListener('input', performSearch);
            
            // Allow Enter key to trigger search
            document.getElementById('searchBox').addEventListener('keypress', function(e) {
                if (e.key === 'Enter') {
                    performSearch();
                }
            });
        }
    </script>
</body>
</html>"""
    
    def save_to_file(self, html_content: str, filename: str = None) -> bool:
        """
        Save HTML content to file
        
        Args:
            html_content: HTML string to save
            filename: Output filename
            
        Returns:
            True if successful, False otherwise
        """
        if filename is None:
            filename = config.OUTPUT_HTML_FILE
        
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(html_content)
            return True
        except Exception as e:
            print(f"❌ Error saving HTML file: {e}")
            return False


def main():
    """Test function for HTML generator"""
    # Sample data for testing
    sample_unread = {
        "unread_count": 5,
        "important_emails": [
            {
                "sender_name": "John Supervisor",
                "sender_email": "supervisor@company.com",
                "subject": "Urgent: Project deadline",
                "received_time": datetime.now()
            }
        ],
        "other_emails": [
            {
                "sender_name": "Jane Colleague",
                "sender_email": "jane@company.com",
                "subject": "Meeting notes",
                "received_time": datetime.now()
            }
        ]
    }
    
    sample_latest = [
        {
            "sender_name": "Bob Client",
            "sender_email": "bob@client.com",
            "subject": "Question about invoice",
            "received_time": datetime.now(),
            "is_unread": False
        }
    ]
    
    generator = HTMLGenerator()
    html_content = generator.generate_dashboard(sample_unread, sample_latest)
    
    if generator.save_to_file(html_content, "test_output.html"):
        print("✅ Test HTML file generated: test_output.html")
    else:
        print("❌ Failed to generate test HTML file")


if __name__ == "__main__":
    main()
