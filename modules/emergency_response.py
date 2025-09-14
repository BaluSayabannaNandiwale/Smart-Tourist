"""
Emergency Response System
Handles emergency alerts, notifications, and coordination with authorities
"""

import json
import time
import threading
from datetime import datetime, timedelta
from plyer import notification
import requests

class EmergencyResponseSystem:
    def __init__(self):
        self.active_emergencies = {}
        self.emergency_contacts = {}
        self.response_protocols = {}
        self.alert_history = []
        self.is_monitoring = True
        
        # Initialize emergency protocols
        self.initialize_protocols()
        
        # Start emergency monitoring
        self.start_monitoring()
    
    def initialize_protocols(self):
        """Initialize emergency response protocols"""
        self.response_protocols = {
            'medical': {
                'priority': 'critical',
                'contacts': ['911', 'local_hospital', 'embassy_medical'],
                'immediate_actions': [
                    'Call emergency services',
                    'Share exact location',
                    'Provide medical condition details',
                    'Stay on line with dispatcher'
                ],
                'auto_escalate_minutes': 2
            },
            'security': {
                'priority': 'high',
                'contacts': ['911', 'local_police', 'embassy_security'],
                'immediate_actions': [
                    'Contact local police',
                    'Share location and situation',
                    'Find safe location if possible',
                    'Document incident details'
                ],
                'auto_escalate_minutes': 5
            },
            'general': {
                'priority': 'medium',
                'contacts': ['tourist_helpline', 'embassy_general'],
                'immediate_actions': [
                    'Assess immediate danger',
                    'Contact appropriate authorities',
                    'Move to safe location',
                    'Update emergency contacts'
                ],
                'auto_escalate_minutes': 10
            },
            'natural_disaster': {
                'priority': 'critical',
                'contacts': ['emergency_management', '911', 'embassy_emergency'],
                'immediate_actions': [
                    'Follow local evacuation procedures',
                    'Contact emergency services',
                    'Find designated safe areas',
                    'Monitor official communications'
                ],
                'auto_escalate_minutes': 1
            }
        }
        
        # Sample emergency contacts (in real app, these would be configurable)
        self.emergency_contacts = {
            'primary_contact': {
                'name': 'Emergency Contact',
                'phone': '+1-555-0123',
                'relationship': 'Family',
                'notify_always': True
            },
            'secondary_contact': {
                'name': 'Travel Companion',
                'phone': '+1-555-0456',
                'relationship': 'Friend',
                'notify_always': False
            },
            'embassy': {
                'name': 'Embassy Emergency Line',
                'phone': '+1-555-0789',
                'available_24h': True,
                'services': ['citizen_services', 'emergency_assistance']
            },
            'local_emergency': {
                'name': 'Local Emergency Services',
                'phone': '911',
                'available_24h': True,
                'services': ['police', 'fire', 'medical']
            }
        }
    
    def trigger_emergency_alert(self, emergency_type, location, user_data, additional_info=None):
        """Trigger an emergency alert"""
        emergency_id = self.generate_emergency_id()
        
        emergency = {
            'id': emergency_id,
            'type': emergency_type,
            'location': location,
            'user_data': user_data,
            'additional_info': additional_info or {},
            'timestamp': datetime.now().isoformat(),
            'status': 'active',
            'notifications_sent': [],
            'response_log': [],
            'escalation_level': 1
        }
        
        # Store active emergency
        self.active_emergencies[emergency_id] = emergency
        
        # Execute immediate response
        self.execute_immediate_response(emergency)
        
        # Schedule escalation if needed
        self.schedule_escalation(emergency)
        
        # Add to history
        self.alert_history.append(emergency.copy())
        
        return emergency_id
    
    def generate_emergency_id(self):
        """Generate unique emergency ID"""
        timestamp = str(int(time.time()))
        return f"EMG_{timestamp}"
    
    def execute_immediate_response(self, emergency):
        """Execute immediate emergency response actions"""
        emergency_type = emergency['type']
        protocol = self.response_protocols.get(emergency_type, self.response_protocols['general'])
        
        try:
            # Send local notification
            self.send_local_notification(emergency)
            
            # Notify emergency contacts
            self.notify_emergency_contacts(emergency)
            
            # Send location to authorities (simulated)
            self.send_location_to_authorities(emergency)
            
            # Log immediate actions
            for action in protocol['immediate_actions']:
                self.log_response_action(emergency['id'], 'immediate', action)
            
            # Send to external emergency services (simulated)
            self.contact_emergency_services(emergency)
            
            print(f"🚨 Emergency alert triggered: {emergency['id']}")
            print(f"Type: {emergency_type}")
            print(f"Location: {emergency['location']}")
            
        except Exception as e:
            print(f"Emergency response error: {e}")
            self.log_response_action(emergency['id'], 'error', f"Response error: {e}")
    
    def send_local_notification(self, emergency):
        """Send local device notification"""
        try:
            title = f"🚨 Emergency Alert - {emergency['type'].title()}"
            message = f"Emergency services have been notified. Emergency ID: {emergency['id']}"
            
            notification.notify(
                title=title,
                message=message,
                timeout=10
            )
            
            self.log_response_action(emergency['id'], 'notification', 'Local notification sent')
            
        except Exception as e:
            print(f"Local notification error: {e}")
    
    def notify_emergency_contacts(self, emergency):
        """Notify registered emergency contacts"""
        try:
            for contact_id, contact in self.emergency_contacts.items():
                if contact.get('notify_always', False) or emergency['type'] in ['medical', 'security']:
                    # Simulate sending notification
                    notification_data = {
                        'contact': contact['name'],
                        'phone': contact['phone'],
                        'emergency_id': emergency['id'],
                        'type': emergency['type'],
                        'location': emergency['location'],
                        'timestamp': emergency['timestamp']
                    }
                    
                    # In real app, this would send SMS/call
                    self.simulate_contact_notification(notification_data)
                    
                    emergency['notifications_sent'].append(contact_id)
                    self.log_response_action(
                        emergency['id'], 
                        'contact_notification', 
                        f"Notified {contact['name']}"
                    )
            
        except Exception as e:
            print(f"Contact notification error: {e}")
    
    def simulate_contact_notification(self, notification_data):
        """Simulate sending notification to contact"""
        print(f"📞 Notifying {notification_data['contact']} at {notification_data['phone']}")
        print(f"   Emergency: {notification_data['emergency_id']}")
        print(f"   Type: {notification_data['type']}")
        print(f"   Location: {notification_data['location']}")
    
    def send_location_to_authorities(self, emergency):
        """Send precise location data to authorities"""
        try:
            location_data = {
                'emergency_id': emergency['id'],
                'coordinates': emergency['location'],
                'accuracy': emergency['location'].get('accuracy', 'unknown'),
                'timestamp': emergency['timestamp'],
                'user_id': emergency['user_data'].get('user_id', 'unknown')
            }
            
            # In real app, this would send to emergency services API
            print(f"📍 Location sent to authorities: {location_data}")
            
            self.log_response_action(
                emergency['id'], 
                'location_sharing', 
                'Location sent to authorities'
            )
            
        except Exception as e:
            print(f"Location sharing error: {e}")
    
    def contact_emergency_services(self, emergency):
        """Contact appropriate emergency services"""
        try:
            emergency_type = emergency['type']
            protocol = self.response_protocols.get(emergency_type, self.response_protocols['general'])
            
            for contact_type in protocol['contacts']:
                if contact_type in self.emergency_contacts:
                    contact = self.emergency_contacts[contact_type]
                    
                    # Simulate emergency service contact
                    service_data = {
                        'emergency_id': emergency['id'],
                        'service': contact['name'],
                        'phone': contact['phone'],
                        'type': emergency_type,
                        'priority': protocol['priority'],
                        'location': emergency['location'],
                        'user_data': emergency['user_data']
                    }
                    
                    self.simulate_emergency_service_contact(service_data)
                    
                    self.log_response_action(
                        emergency['id'], 
                        'service_contact', 
                        f"Contacted {contact['name']}"
                    )
            
        except Exception as e:
            print(f"Emergency service contact error: {e}")
    
    def simulate_emergency_service_contact(self, service_data):
        """Simulate contacting emergency services"""
        print(f"🚑 Contacting {service_data['service']} at {service_data['phone']}")
        print(f"   Emergency ID: {service_data['emergency_id']}")
        print(f"   Priority: {service_data['priority']}")
        print(f"   Type: {service_data['type']}")
    
    def schedule_escalation(self, emergency):
        """Schedule automatic escalation if no response"""
        def escalate():
            try:
                time.sleep(self.get_escalation_time(emergency['type']) * 60)  # Convert to seconds
                
                if emergency['id'] in self.active_emergencies:
                    if self.active_emergencies[emergency['id']]['status'] == 'active':
                        self.escalate_emergency(emergency['id'])
                        
            except Exception as e:
                print(f"Escalation scheduling error: {e}")
        
        escalation_thread = threading.Thread(target=escalate, daemon=True)
        escalation_thread.start()
    
    def get_escalation_time(self, emergency_type):
        """Get escalation time for emergency type"""
        protocol = self.response_protocols.get(emergency_type, self.response_protocols['general'])
        return protocol.get('auto_escalate_minutes', 10)
    
    def escalate_emergency(self, emergency_id):
        """Escalate emergency to higher level"""
        if emergency_id not in self.active_emergencies:
            return False
        
        emergency = self.active_emergencies[emergency_id]
        emergency['escalation_level'] += 1
        
        try:
            # Send escalation notifications
            self.send_escalation_notifications(emergency)
            
            # Contact additional authorities
            self.contact_escalation_authorities(emergency)
            
            self.log_response_action(
                emergency_id, 
                'escalation', 
                f"Escalated to level {emergency['escalation_level']}"
            )
            
            print(f"⚠️ Emergency {emergency_id} escalated to level {emergency['escalation_level']}")
            
            # Schedule next escalation
            if emergency['escalation_level'] < 3:
                self.schedule_escalation(emergency)
            
            return True
            
        except Exception as e:
            print(f"Escalation error: {e}")
            return False
    
    def send_escalation_notifications(self, emergency):
        """Send notifications for escalated emergency"""
        try:
            # Notify all contacts for escalated emergencies
            for contact_id, contact in self.emergency_contacts.items():
                if contact_id not in emergency['notifications_sent']:
                    notification_data = {
                        'contact': contact['name'],
                        'phone': contact['phone'],
                        'emergency_id': emergency['id'],
                        'type': emergency['type'],
                        'escalation_level': emergency['escalation_level'],
                        'location': emergency['location']
                    }
                    
                    self.simulate_contact_notification(notification_data)
                    emergency['notifications_sent'].append(contact_id)
            
            # Send urgent local notification
            notification.notify(
                title=f"🚨 URGENT: Emergency Escalated",
                message=f"Emergency {emergency['id']} escalated to level {emergency['escalation_level']}",
                timeout=15
            )
            
        except Exception as e:
            print(f"Escalation notification error: {e}")
    
    def contact_escalation_authorities(self, emergency):
        """Contact higher-level authorities for escalated emergency"""
        try:
            # Contact embassy for all escalated emergencies
            if 'embassy' in self.emergency_contacts:
                embassy = self.emergency_contacts['embassy']
                print(f"🏛️ Contacting {embassy['name']} for escalated emergency")
            
            # Contact international emergency services if level 3
            if emergency['escalation_level'] >= 3:
                print("🌍 Contacting international emergency coordination")
            
        except Exception as e:
            print(f"Escalation authority contact error: {e}")
    
    def resolve_emergency(self, emergency_id, resolution_notes=None):
        """Mark emergency as resolved"""
        if emergency_id not in self.active_emergencies:
            return False
        
        try:
            emergency = self.active_emergencies[emergency_id]
            emergency['status'] = 'resolved'
            emergency['resolved_at'] = datetime.now().isoformat()
            emergency['resolution_notes'] = resolution_notes or 'Emergency resolved'
            
            # Send resolution notification
            notification.notify(
                title="✅ Emergency Resolved",
                message=f"Emergency {emergency_id} has been resolved",
                timeout=10
            )
            
            self.log_response_action(emergency_id, 'resolution', 'Emergency resolved')
            
            # Remove from active emergencies
            del self.active_emergencies[emergency_id]
            
            print(f"✅ Emergency {emergency_id} resolved")
            return True
            
        except Exception as e:
            print(f"Emergency resolution error: {e}")
            return False
    
    def log_response_action(self, emergency_id, action_type, description):
        """Log response action"""
        if emergency_id in self.active_emergencies:
            action = {
                'timestamp': datetime.now().isoformat(),
                'type': action_type,
                'description': description
            }
            
            self.active_emergencies[emergency_id]['response_log'].append(action)
    
    def check_pending_alerts(self):
        """Check for pending emergency alerts"""
        try:
            active_count = len(self.active_emergencies)
            
            if active_count > 0:
                for emergency_id, emergency in self.active_emergencies.items():
                    # Check if emergency has been active too long
                    start_time = datetime.fromisoformat(emergency['timestamp'])
                    elapsed = datetime.now() - start_time
                    
                    if elapsed > timedelta(hours=1) and emergency['escalation_level'] < 3:
                        print(f"⚠️ Long-running emergency detected: {emergency_id}")
            
            return {
                'active_emergencies': active_count,
                'recent_alerts': len([a for a in self.alert_history 
                                    if datetime.fromisoformat(a['timestamp']) > 
                                    datetime.now() - timedelta(hours=24)])
            }
            
        except Exception as e:
            print(f"Pending alerts check error: {e}")
            return {'active_emergencies': 0, 'recent_alerts': 0}
    
    def get_emergency_status(self, emergency_id):
        """Get status of specific emergency"""
        if emergency_id in self.active_emergencies:
            return self.active_emergencies[emergency_id]
        
        # Check in history
        for alert in self.alert_history:
            if alert['id'] == emergency_id:
                return alert
        
        return None
    
    def get_active_emergencies(self):
        """Get all active emergencies"""
        return list(self.active_emergencies.values())
    
    def get_emergency_history(self, days=7):
        """Get emergency history for specified days"""
        cutoff_date = datetime.now() - timedelta(days=days)
        
        history = []
        for alert in self.alert_history:
            alert_time = datetime.fromisoformat(alert['timestamp'])
            if alert_time >= cutoff_date:
                history.append(alert)
        
        return sorted(history, key=lambda x: x['timestamp'], reverse=True)
    
    def start_monitoring(self):
        """Start background emergency monitoring"""
        def monitor():
            while self.is_monitoring:
                try:
                    self.check_pending_alerts()
                    time.sleep(60)  # Check every minute
                except Exception as e:
                    print(f"Emergency monitoring error: {e}")
                    time.sleep(120)  # Wait longer on error
        
        monitor_thread = threading.Thread(target=monitor, daemon=True)
        monitor_thread.start()
    
    def stop_monitoring(self):
        """Stop emergency monitoring"""
        self.is_monitoring = False
    
    def update_emergency_contacts(self, contacts):
        """Update emergency contact information"""
        try:
            self.emergency_contacts.update(contacts)
            return True
        except Exception as e:
            print(f"Contact update error: {e}")
            return False
    
    def test_emergency_system(self):
        """Test the emergency response system"""
        test_location = {'lat': 40.7128, 'lon': -74.0060, 'accuracy': 10}
        test_user = {'user_id': 'test_user', 'name': 'Test User'}
        
        print("🧪 Testing emergency response system...")
        
        # Test emergency alert
        emergency_id = self.trigger_emergency_alert(
            'general', 
            test_location, 
            test_user, 
            {'test': True}
        )
        
        print(f"✅ Test emergency created: {emergency_id}")
        
        # Wait a bit then resolve
        time.sleep(5)
        self.resolve_emergency(emergency_id, "Test completed successfully")
        
        return emergency_id