"""
Additional screens for the Smart Tourist Safety System
"""

from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.progressbar import ProgressBar
from kivy.uix.popup import Popup
from kivy.clock import Clock
from datetime import datetime

class MonitoringScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = 'monitoring'
        
        layout = BoxLayout(orientation='vertical', padding=20, spacing=20)
        
        title = Label(
            text='AI Monitoring Dashboard',
            font_size='20sp',
            size_hint_y=0.1
        )
        
        # AI Status
        ai_status = Label(
            text='AI Monitoring: ACTIVE',
            font_size='16sp',
            color=(0, 1, 0, 1),
            size_hint_y=0.1
        )
        
        # Risk Assessment
        risk_label = Label(
            text='Current Risk Level: LOW',
            font_size='16sp',
            color=(0, 1, 0, 1),
            size_hint_y=0.1
        )
        
        # Progress bars for different metrics
        location_layout = BoxLayout(orientation='horizontal', size_hint_y=0.1)
        location_layout.add_widget(Label(text='Location Safety:', size_hint_x=0.5))
        location_progress = ProgressBar(max=100, value=85, size_hint_x=0.5)
        location_layout.add_widget(location_progress)
        
        behavior_layout = BoxLayout(orientation='horizontal', size_hint_y=0.1)
        behavior_layout.add_widget(Label(text='Behavior Analysis:', size_hint_x=0.5))
        behavior_progress = ProgressBar(max=100, value=92, size_hint_x=0.5)
        behavior_layout.add_widget(behavior_progress)
        
        # Recent alerts
        alerts_title = Label(
            text='Recent AI Alerts:',
            font_size='16sp',
            size_hint_y=0.1
        )
        
        alerts_text = Label(
            text='• No anomalies detected\n• Location pattern normal\n• Behavior analysis: Safe',
            font_size='14sp',
            size_hint_y=0.2,
            text_size=(None, None),
            halign='left'
        )
        
        # Control buttons
        refresh_btn = Button(
            text='Refresh Analysis',
            size_hint_y=0.1,
            on_press=self.refresh_analysis
        )
        
        back_btn = Button(
            text='Back to Dashboard',
            size_hint_y=0.1,
            on_press=self.go_back
        )
        
        layout.add_widget(title)
        layout.add_widget(ai_status)
        layout.add_widget(risk_label)
        layout.add_widget(location_layout)
        layout.add_widget(behavior_layout)
        layout.add_widget(alerts_title)
        layout.add_widget(alerts_text)
        layout.add_widget(refresh_btn)
        layout.add_widget(back_btn)
        
        self.add_widget(layout)
        self.risk_label = risk_label
        self.alerts_text = alerts_text
    
    def refresh_analysis(self, instance):
        self.alerts_text.text = f"Updated at {datetime.now().strftime('%H:%M:%S')}\n• AI analysis running...\n• All systems normal"
    
    def go_back(self, instance):
        self.manager.current = 'dashboard'

class ProfileScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = 'profile'
        
        layout = BoxLayout(orientation='vertical', padding=20, spacing=20)
        
        title = Label(
            text='Digital ID Profile',
            font_size='20sp',
            size_hint_y=0.1
        )
        
        # Profile info grid
        info_grid = GridLayout(cols=2, size_hint_y=0.4, spacing=10)
        
        info_grid.add_widget(Label(text='Name:', halign='right'))
        info_grid.add_widget(Label(text='Tourist User', halign='left'))
        
        info_grid.add_widget(Label(text='Digital ID:', halign='right'))
        info_grid.add_widget(Label(text='TSD-ABC123456', halign='left'))
        
        info_grid.add_widget(Label(text='Verification:', halign='right'))
        info_grid.add_widget(Label(text='✅ Verified', halign='left', color=(0, 1, 0, 1)))
        
        info_grid.add_widget(Label(text='Reputation:', halign='right'))
        info_grid.add_widget(Label(text='⭐ Excellent (95/100)', halign='left'))
        
        info_grid.add_widget(Label(text='Joined:', halign='right'))
        info_grid.add_widget(Label(text='2024-09-08', halign='left'))
        
        info_grid.add_widget(Label(text='Blockchain Hash:', halign='right'))
        info_grid.add_widget(Label(text='0x1a2b3c...', halign='left'))
        
        # Action buttons
        qr_btn = Button(
            text='Show QR Code',
            size_hint_y=0.1,
            on_press=self.show_qr_code
        )
        
        backup_btn = Button(
            text='Backup Digital ID',
            size_hint_y=0.1,
            on_press=self.backup_id
        )
        
        settings_btn = Button(
            text='Privacy Settings',
            size_hint_y=0.1,
            on_press=self.show_settings
        )
        
        back_btn = Button(
            text='Back to Dashboard',
            size_hint_y=0.1,
            on_press=self.go_back
        )
        
        layout.add_widget(title)
        layout.add_widget(info_grid)
        layout.add_widget(qr_btn)
        layout.add_widget(backup_btn)
        layout.add_widget(settings_btn)
        layout.add_widget(back_btn)
        
        self.add_widget(layout)
    
    def show_qr_code(self, instance):
        popup = Popup(
            title='QR Code',
            content=Label(text='📱 QR Code would be displayed here\nfor identity verification'),
            size_hint=(0.8, 0.5)
        )
        popup.open()
    
    def backup_id(self, instance):
        popup = Popup(
            title='Backup Complete',
            content=Label(text='✅ Digital ID backed up securely\nto encrypted storage'),
            size_hint=(0.8, 0.5)
        )
        popup.open()
    
    def show_settings(self, instance):
        popup = Popup(
            title='Privacy Settings',
            content=Label(text='🔒 Privacy settings panel\nwould be displayed here'),
            size_hint=(0.8, 0.5)
        )
        popup.open()
    
    def go_back(self, instance):
        self.manager.current = 'dashboard'

class RegistrationFormScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = 'registration_form'
        
        layout = BoxLayout(orientation='vertical', padding=20, spacing=15)
        
        title = Label(
            text='Create Digital Tourist ID',
            font_size='20sp',
            size_hint_y=0.1
        )
        
        # Form fields
        form_layout = GridLayout(cols=2, size_hint_y=0.6, spacing=10)
        
        form_layout.add_widget(Label(text='Full Name:'))
        self.name_input = TextInput(multiline=False, hint_text='Enter your full name')
        form_layout.add_widget(self.name_input)
        
        form_layout.add_widget(Label(text='Email:'))
        self.email_input = TextInput(multiline=False, hint_text='your@email.com')
        form_layout.add_widget(self.email_input)
        
        form_layout.add_widget(Label(text='Passport Number:'))
        self.passport_input = TextInput(multiline=False, hint_text='Passport number')
        form_layout.add_widget(self.passport_input)
        
        form_layout.add_widget(Label(text='Nationality:'))
        self.nationality_input = TextInput(multiline=False, hint_text='Your nationality')
        form_layout.add_widget(self.nationality_input)
        
        form_layout.add_widget(Label(text='Emergency Contact:'))
        self.emergency_input = TextInput(multiline=False, hint_text='+1-555-0123')
        form_layout.add_widget(self.emergency_input)
        
        # Buttons
        create_btn = Button(
            text='Create Blockchain ID',
            size_hint_y=0.1,
            background_color=(0, 0.8, 0, 1),
            on_press=self.create_digital_id
        )
        
        back_btn = Button(
            text='Back',
            size_hint_y=0.1,
            on_press=self.go_back
        )
        
        layout.add_widget(title)
        layout.add_widget(form_layout)
        layout.add_widget(create_btn)
        layout.add_widget(back_btn)
        
        self.add_widget(layout)
    
    def create_digital_id(self, instance):
        # Validate inputs
        if not all([
            self.name_input.text.strip(),
            self.email_input.text.strip(),
            self.passport_input.text.strip(),
            self.nationality_input.text.strip()
        ]):
            popup = Popup(
                title='Error',
                content=Label(text='Please fill in all required fields'),
                size_hint=(0.8, 0.5)
            )
            popup.open()
            return
        
        # Show creation progress
        self.show_creation_popup()
    
    def show_creation_popup(self):
        content = BoxLayout(orientation='vertical', spacing=10)
        
        progress_label = Label(text='Creating Blockchain Digital ID...')
        progress_bar = ProgressBar(max=100, value=0)
        
        content.add_widget(progress_label)
        content.add_widget(progress_bar)
        
        self.creation_popup = Popup(
            title='Creating Digital ID',
            content=content,
            size_hint=(0.8, 0.4),
            auto_dismiss=False
        )
        
        self.creation_popup.open()
        
        # Simulate creation progress
        self.progress_bar = progress_bar
        self.progress_label = progress_label
        Clock.schedule_interval(self.update_progress, 0.1)
    
    def update_progress(self, dt):
        self.progress_bar.value += 2
        
        if self.progress_bar.value >= 100:
            Clock.unschedule(self.update_progress)
            self.creation_popup.dismiss()
            
            # Show success
            success_popup = Popup(
                title='Success!',
                content=Label(text='✅ Digital ID created successfully!\nBlockchain ID: TSD-' + 
                             self.passport_input.text[:6].upper()),
                size_hint=(0.8, 0.5)
            )
            success_popup.open()
            
            # Navigate to dashboard after a delay
            Clock.schedule_once(lambda dt: self.go_to_dashboard(), 3.0)
            
            return False
    
    def go_to_dashboard(self):
        self.manager.current = 'dashboard'
    
    def go_back(self, instance):
        self.manager.current = 'registration'

class SafeZonesScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = 'safe_zones'
        
        layout = BoxLayout(orientation='vertical', padding=20, spacing=15)
        
        title = Label(
            text='Safe Zones & Navigation',
            font_size='20sp',
            size_hint_y=0.1
        )
        
        # Map placeholder
        map_label = Label(
            text='🗺️ Interactive Map\n(Would show real map with zones)',
            font_size='16sp',
            size_hint_y=0.3
        )
        
        # Safe zones list
        zones_title = Label(
            text='Nearby Safe Zones:',
            font_size='16sp',
            size_hint_y=0.08
        )
        
        zones_list = Label(
            text='🏨 Hotel District (0.2 km)\n🏛️ Embassy Area (0.5 km)\n🚓 Police Station (0.8 km)\n🏥 Medical Center (1.2 km)',
            font_size='14sp',
            size_hint_y=0.25,
            halign='left'
        )
        
        # Navigation buttons
        nav_layout = GridLayout(cols=2, size_hint_y=0.15, spacing=10)
        
        nearest_btn = Button(text='Navigate to Nearest', on_press=self.navigate_nearest)
        nav_layout.add_widget(nearest_btn)
        
        custom_btn = Button(text='Custom Destination', on_press=self.custom_navigation)
        nav_layout.add_widget(custom_btn)
        
        back_btn = Button(
            text='Back to Location',
            size_hint_y=0.1,
            on_press=self.go_back
        )
        
        layout.add_widget(title)
        layout.add_widget(map_label)
        layout.add_widget(zones_title)
        layout.add_widget(zones_list)
        layout.add_widget(nav_layout)
        layout.add_widget(back_btn)
        
        self.add_widget(layout)
    
    def navigate_nearest(self, instance):
        popup = Popup(
            title='Navigation Started',
            content=Label(text='🧭 Navigating to Hotel District\nEstimated time: 3 minutes'),
            size_hint=(0.8, 0.5)
        )
        popup.open()
    
    def custom_navigation(self, instance):
        popup = Popup(
            title='Custom Navigation',
            content=Label(text='🎯 Enter destination address\nor select from map'),
            size_hint=(0.8, 0.5)
        )
        popup.open()
    
    def go_back(self, instance):
        self.manager.current = 'location'