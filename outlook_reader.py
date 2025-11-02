"""
Outlook Email Reader Module
Handles all interactions with Microsoft Outlook
"""

import win32com.client
import pythoncom
from datetime import datetime
from typing import Dict, List
import config


class OutlookReader:
    """Class to handle reading emails from Outlook"""
    
    def __init__(self):
        """Initialize Outlook connection"""
        self.outlook = None
        self.mapi = None
        self.inbox = None
        
    def connect(self):
        """Establish connection to Outlook"""
        try:
            pythoncom.CoInitialize()
            self.outlook = win32com.client.Dispatch("Outlook.Application")
            self.mapi = self.outlook.GetNamespace("MAPI")
            self.inbox = self.mapi.GetDefaultFolder(6)  # 6 = olFolderInbox
            return True
        except Exception as e:
            print(f"❌ Error connecting to Outlook: {e}")
            return False
    
    def disconnect(self):
        """Clean up COM connection"""
        try:
            pythoncom.CoUninitialize()
        except:
            pass
    
    def read_unread_emails(self, max_unread: int = None) -> Dict:
        """
        Read unread emails from Inbox
        
        Args:
            max_unread: Maximum number of unread emails to fetch
            
        Returns:
            Dictionary containing unread_count, important_emails, and other_emails
        """
        if max_unread is None:
            max_unread = config.MAX_UNREAD_TO_SHOW
            
        items = self.inbox.Items
        
        # Get only real emails (IPM.Note) that are unread
        unread_items = items.Restrict(
            "[MessageClass] = 'IPM.Note' AND [Unread] = True"
        )
        
        # Sort newest first
        unread_items.Sort("[ReceivedTime]", True)
        
        unread_count = unread_items.Count
        
        important_emails = []  # from supervisor
        other_emails = []      # everyone else
        
        to_fetch = min(max_unread, unread_count)
        
        for idx in range(1, to_fetch + 1):
            try:
                mail = unread_items.Item(idx)
                
                # Check it's actually a MailItem (Class 43)
                if getattr(mail, "Class", None) != 43:
                    continue
                
                email_info = self._extract_email_info(mail)
                
                # Normalize email casing before comparing
                if email_info['sender_email'].lower() == config.SUPERVISOR_EMAIL.lower():
                    important_emails.append(email_info)
                else:
                    other_emails.append(email_info)
                    
            except Exception as inner_e:
                print(f"[Skip] Could not read unread item {idx}: {inner_e}")
        
        return {
            "unread_count": unread_count,
            "important_emails": important_emails,
            "other_emails": other_emails
        }
    
    def read_latest_emails(self, number_to_read: int = None) -> List[Dict]:
        """
        Read the most recent emails (read or unread)
        
        Args:
            number_to_read: Number of recent emails to fetch
            
        Returns:
            List of email dictionaries
        """
        if number_to_read is None:
            number_to_read = config.LATEST_EMAILS_COUNT
            
        items = self.inbox.Items
        
        # Only real emails
        items = items.Restrict("[MessageClass] = 'IPM.Note'")
        items.Sort("[ReceivedTime]", True)
        
        total = items.Count
        to_read = min(number_to_read, total)
        
        latest_emails = []
        
        for idx in range(1, to_read + 1):
            try:
                message = items.Item(idx)
                if getattr(message, "Class", None) != 43:
                    continue
                
                email_info = self._extract_email_info(message, include_unread_status=True)
                latest_emails.append(email_info)
                
            except Exception as inner_e:
                print(f"Could not read item {idx}: {inner_e}")
        
        return latest_emails
    
    def read_emails_by_date_range(self, start_date: datetime = None, end_date: datetime = None, max_emails: int = 100) -> List[Dict]:
        """
        Read emails within a specific date range
        
        Args:
            start_date: Start date for filtering
            end_date: End date for filtering
            max_emails: Maximum number of emails to fetch
            
        Returns:
            List of email dictionaries
        """
        items = self.inbox.Items
        
        # Build date filter
        filter_parts = ["[MessageClass] = 'IPM.Note'"]
        
        if start_date:
            start_str = start_date.strftime("%m/%d/%Y %H:%M %p")
            filter_parts.append(f"[ReceivedTime] >= '{start_str}'")
        
        if end_date:
            end_str = end_date.strftime("%m/%d/%Y %H:%M %p")
            filter_parts.append(f"[ReceivedTime] <= '{end_str}'")
        
        filter_query = " AND ".join(filter_parts)
        items = items.Restrict(filter_query)
        items.Sort("[ReceivedTime]", True)
        
        total = items.Count
        to_read = min(max_emails, total)
        
        emails = []
        
        for idx in range(1, to_read + 1):
            try:
                message = items.Item(idx)
                if getattr(message, "Class", None) != 43:
                    continue
                
                email_info = self._extract_email_info(message, include_unread_status=True)
                emails.append(email_info)
                
            except Exception as inner_e:
                print(f"Could not read item {idx}: {inner_e}")
        
        return emails
    
    def _extract_email_info(self, mail, include_unread_status: bool = False) -> Dict:
        """
        Extract information from an email object
        
        Args:
            mail: Outlook mail item
            include_unread_status: Whether to include unread status
            
        Returns:
            Dictionary with email information
        """
        sender_name = getattr(mail, "SenderName", "<No Sender Name>")
        sender_email = getattr(mail, "SenderEmailAddress", "<No Sender Email>")
        subject = getattr(mail, "Subject", "<No Subject>")
        received_time = getattr(mail, "ReceivedTime", "<No Time>")
        
        info = {
            "sender_name": sender_name,
            "sender_email": sender_email,
            "subject": subject,
            "received_time": received_time,
        }
        
        if include_unread_status:
            info["is_unread"] = getattr(mail, "Unread", False)
        
        return info
    
    def get_inbox_stats(self) -> Dict:
        """
        Get overall inbox statistics
        
        Returns:
            Dictionary with inbox stats
        """
        items = self.inbox.Items
        items = items.Restrict("[MessageClass] = 'IPM.Note'")
        
        total_emails = items.Count
        
        unread_items = items.Restrict("[Unread] = True")
        total_unread = unread_items.Count
        
        return {
            "total_emails": total_emails,
            "total_unread": total_unread,
            "total_read": total_emails - total_unread
        }


def main():
    """Main function to test the outlook reader"""
    reader = OutlookReader()
    
    if not reader.connect():
        print("Failed to connect to Outlook")
        return
    
    try:
        print("📊 Reading emails from Outlook...")
        
        # Get inbox stats
        stats = reader.get_inbox_stats()
        print(f"\n📈 Inbox Statistics:")
        print(f"   Total emails: {stats['total_emails']}")
        print(f"   Unread: {stats['total_unread']}")
        print(f"   Read: {stats['total_read']}")
        
        # Get unread emails
        unread_data = reader.read_unread_emails()
        print(f"\n📧 Unread Emails:")
        print(f"   Total unread: {unread_data['unread_count']}")
        print(f"   From supervisor: {len(unread_data['important_emails'])}")
        print(f"   Other unread: {len(unread_data['other_emails'])}")
        
        # Get latest emails
        latest_emails = reader.read_latest_emails()
        print(f"\n📨 Latest {len(latest_emails)} emails retrieved")
        
    except Exception as e:
        print(f"❌ Error: {e}")
    finally:
        reader.disconnect()


if __name__ == "__main__":
    main()
