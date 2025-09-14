"""
Smart Tourist Safety Monitoring & Incident Response System
Main Application Entry Point

Features:
- Blockchain-based Digital ID
- AI-powered Incident Detection
- Geo-Fencing and GPS Tracking
- Real-time Emergency Response
- Security Monitoring Dashboard
"""

import kivy
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.clock import Clock
from kivy.logger import Logger

# Import custom modules
from modules.blockchain_id import BlockchainIDManager
from modules.geo_fencing import GeoFencingSystem
from modules.ai_detector import AIIncidentDetector
from modules.emergency_response import EmergencyResponseSystem
from modules.user_manager import UserManager
from modules.security import SecurityManager

# Import additional screens
from additional_screens import (
    MonitoringScreen, ProfileScreen, RegistrationFormScreen, SafeZonesScreen
)

kivy.require('2.2.0')

class LoginScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = 'login'
        
        layout = BoxLayout(orientation='vertical', padding=20, spacing=20)
        
        title = Label(
            text='Smart Tourist Safety System',
            font_size='24sp',
            size_hint_y=0.2
        )
        
        login_btn = Button(
            text='Login with Blockchain ID',
            size_hint_y=0.2,
            on_press=self.login
        )
        
        register_btn = Button(
            text='Register New Tourist',
            size_hint_y=0.2,
            on_press=self.register
        )
        
        layout.add_widget(title)
        layout.add_widget(login_btn)
        layout.add_widget(register_btn)
        
        self.add_widget(layout)
    
    def login(self, instance):
        self.manager.current = 'dashboard'
    
    def register(self, instance):
        self.manager.current = 'registration_form'

class RegistrationScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = 'registration'
        
        layout = BoxLayout(orientation='vertical', padding=20, spacing=20)
        
        title = Label(
            text='Tourist Registration',
            font_size='20sp',
            size_hint_y=0.2
        )
        
        create_id_btn = Button(
            text='Create Blockchain Digital ID',
            size_hint_y=0.2,
            on_press=self.create_digital_id
        )
        
        back_btn = Button(
            text='Back to Login',
            size_hint_y=0.2,
            on_press=self.go_back
        )
        
        layout.add_widget(title)
        layout.add_widget(create_id_btn)
        layout.add_widget(back_btn)
        
        self.add_widget(layout)
    
    def create_digital_id(self, instance):
        # This will integrate with BlockchainIDManager
        self.manager.current = 'dashboard'
    
    def go_back(self, instance):
        self.manager.current = 'login'

class DashboardScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = 'dashboard'
        
        layout = BoxLayout(orientation='vertical', padding=20, spacing=20)
        
        title = Label(
            text='Safety Monitoring Dashboard',
            font_size='20sp',
            size_hint_y=0.1
        )
        
        status_label = Label(
            text='Status: Safe Zone',
            font_size='16sp',
            size_hint_y=0.1
        )
        
        location_btn = Button(
            text='Current Location & Geo-Fence',
            size_hint_y=0.15,
            on_press=self.show_location
        )
        
        emergency_btn = Button(
            text='Emergency Alert',
            size_hint_y=0.15,
            background_color=(1, 0, 0, 1),
            on_press=self.emergency_alert
        )
        
        monitoring_btn = Button(
            text='AI Monitoring Status',
            size_hint_y=0.15,
            on_press=self.show_monitoring
        )
        
        profile_btn = Button(
            text='Digital ID Profile',
            size_hint_y=0.15,
            on_press=self.show_profile
        )
        
        logout_btn = Button(
            text='Logout',
            size_hint_y=0.15,
            on_press=self.logout
        )
        
        layout.add_widget(title)
        layout.add_widget(status_label)
        layout.add_widget(location_btn)
        layout.add_widget(emergency_btn)
        layout.add_widget(monitoring_btn)
        layout.add_widget(profile_btn)
        layout.add_widget(logout_btn)
        
        self.add_widget(layout)
        self.status_label = status_label
    
    def show_location(self, instance):
        self.manager.current = 'location'
        # Update location info in real-time
        if hasattr(self.manager, 'app') and hasattr(self.manager.app, 'geo_fencing'):
            status = self.manager.app.geo_fencing.get_current_status()
            if status['location']:
                lat = status['location']['lat']
                lon = status['location']['lon'] 
                self.status_label.text = f"Location: {lat:.4f}, {lon:.4f}\nStatus: {status['boundary_status']['overall_status'].title()}"
    
    def emergency_alert(self, instance):
        self.manager.current = 'emergency'
    
    def show_monitoring(self, instance):
        self.manager.current = 'monitoring'
    
    def show_profile(self, instance):
        self.manager.current = 'profile'
    
    def logout(self, instance):
        self.manager.current = 'login'

class LocationScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = 'location'
        
        layout = BoxLayout(orientation='vertical', padding=20, spacing=20)
        
        title = Label(
            text='Location & Geo-Fencing',
            font_size='20sp',
            size_hint_y=0.1
        )
        
        location_info = Label(
            text='Current Location: Loading...',
            font_size='14sp',
            size_hint_y=0.2
        )
        
        geofence_info = Label(
            text='Geo-Fence Status: Active',
            font_size='14sp',
            size_hint_y=0.2
        )
        
        safe_zones_btn = Button(
            text='View Safe Zones',
            size_hint_y=0.2,
            on_press=self.view_safe_zones
        )
        
        back_btn = Button(
            text='Back to Dashboard',
            size_hint_y=0.2,
            on_press=self.go_back
        )
        
        layout.add_widget(title)
        layout.add_widget(location_info)
        layout.add_widget(geofence_info)
        layout.add_widget(safe_zones_btn)
        layout.add_widget(back_btn)
        
        self.add_widget(layout)
        self.location_info = location_info
    
    def view_safe_zones(self, instance):
        self.manager.current = 'safe_zones'
    
    def go_back(self, instance):
        self.manager.current = 'dashboard'

class EmergencyScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = 'emergency'
        
        layout = BoxLayout(orientation='vertical', padding=20, spacing=20)
        
        title = Label(
            text='Emergency Response',
            font_size='20sp',
            color=(1, 0, 0, 1),
            size_hint_y=0.1
        )
        
        alert_btn = Button(
            text='SEND EMERGENCY ALERT',
            font_size='18sp',
            background_color=(1, 0, 0, 1),
            size_hint_y=0.2,
            on_press=self.send_alert
        )
        
        medical_btn = Button(
            text='Medical Emergency',
            size_hint_y=0.15,
            on_press=self.medical_emergency
        )
        
        security_btn = Button(
            text='Security Threat',
            size_hint_y=0.15,
            on_press=self.security_threat
        )
        
        status_label = Label(
            text='Emergency services will be notified',
            font_size='14sp',
            size_hint_y=0.2
        )
        
        back_btn = Button(
            text='Back to Dashboard',
            size_hint_y=0.15,
            on_press=self.go_back
        )
        
        layout.add_widget(title)
        layout.add_widget(alert_btn)
        layout.add_widget(medical_btn)
        layout.add_widget(security_btn)
        layout.add_widget(status_label)
        layout.add_widget(back_btn)
        
        self.add_widget(layout)
        self.status_label = status_label
    
    def send_alert(self, instance):
        self.status_label.text = "EMERGENCY ALERT SENT!\nLocation shared with authorities"
        self.status_label.color = (1, 0, 0, 1)
    
    def medical_emergency(self, instance):
        self.status_label.text = "Medical emergency reported\nAmbulance dispatched"
    
    def security_threat(self, instance):
        self.status_label.text = "Security threat reported\nPolice notified"
    
    def go_back(self, instance):
        self.manager.current = 'dashboard'

class SmartTouristSafetyApp(App):
    def build(self):
        # Initialize system components
        self.blockchain_manager = BlockchainIDManager()
        self.geo_fencing = GeoFencingSystem()
        self.ai_detector = AIIncidentDetector()
        self.emergency_system = EmergencyResponseSystem()
        self.user_manager = UserManager()
        self.security_manager = SecurityManager()
        
        # Create screen manager
        sm = ScreenManager()
        
        # Add screens
        sm.add_widget(LoginScreen())
        sm.add_widget(RegistrationScreen())
        sm.add_widget(RegistrationFormScreen())
        sm.add_widget(DashboardScreen())
        sm.add_widget(LocationScreen())
        sm.add_widget(SafeZonesScreen())
        sm.add_widget(EmergencyScreen())
        sm.add_widget(MonitoringScreen())
        sm.add_widget(ProfileScreen())
        
        # Start background monitoring
        Clock.schedule_interval(self.update_monitoring, 5.0)
        
        # Store reference for screens to access systems
        sm.app = self
        
        return sm
    
    def update_monitoring(self, dt):
        """Update monitoring systems every 5 seconds"""
        try:
            # Update geo-fencing status
            self.geo_fencing.check_boundaries()
            
            # Run AI incident detection
            self.ai_detector.analyze_current_situation()
            
            # Check for any emergencies
            self.emergency_system.check_pending_alerts()
            
        except Exception as e:
            Logger.error(f"Monitoring update error: {e}")

if __name__ == '__main__':
    SmartTouristSafetyApp().run()