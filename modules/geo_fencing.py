"""
Geo-Fencing System for Tourist Safety
Handles GPS tracking, safe zone monitoring, and location-based alerts
"""

import math
import time
import json
from datetime import datetime, timedelta
from geopy.distance import geodesic
from plyer import gps
import threading

class GeoFencingSystem:
    def __init__(self):
        self.current_location = {'lat': 0.0, 'lon': 0.0, 'accuracy': 0}
        self.safe_zones = []
        self.danger_zones = []
        self.geofences = []
        self.location_history = []
        self.alerts = []
        self.is_tracking = False
        self.location_callbacks = []
        
        # Initialize with some sample safe zones
        self.initialize_default_zones()
        
        # Start GPS tracking
        self.start_location_tracking()
    
    def initialize_default_zones(self):
        """Initialize default safe and danger zones"""
        # Sample safe zones (hotels, tourist centers, embassies)
        self.safe_zones = [
            {
                'id': 'hotel_district',
                'name': 'Hotel District',
                'center': {'lat': 40.7128, 'lon': -74.0060},  # NYC example
                'radius': 500,  # meters
                'type': 'safe',
                'description': 'Main hotel and accommodation area'
            },
            {
                'id': 'tourist_center',
                'name': 'Tourist Information Center',
                'center': {'lat': 40.7589, 'lon': -73.9851},
                'radius': 200,
                'type': 'safe',
                'description': 'Official tourist information and assistance'
            },
            {
                'id': 'embassy_area',
                'name': 'Embassy District',
                'center': {'lat': 40.7505, 'lon': -73.9934},
                'radius': 300,
                'type': 'safe',
                'description': 'Embassy and consulate area'
            }
        ]
        
        # Sample danger zones
        self.danger_zones = [
            {
                'id': 'high_crime_area',
                'name': 'High Crime Rate Area',
                'center': {'lat': 40.6892, 'lon': -74.0445},
                'radius': 800,
                'type': 'danger',
                'risk_level': 'high',
                'description': 'Area with elevated crime statistics'
            }
        ]
        
        # Combine all zones into geofences
        self.geofences = self.safe_zones + self.danger_zones
    
    def start_location_tracking(self):
        """Start GPS location tracking"""
        try:
            self.is_tracking = True
            # In a real app, this would use plyer.gps
            # For demo, we'll simulate location updates
            self.simulate_location_updates()
        except Exception as e:
            print(f"GPS tracking error: {e}")
            # Fallback to simulated location
            self.simulate_location_updates()
    
    def simulate_location_updates(self):
        """Simulate GPS location updates for demo"""
        def update_location():
            # Simulate movement around NYC
            base_lat = 40.7128
            base_lon = -74.0060
            
            import random
            
            while self.is_tracking:
                # Simulate small movements
                lat_offset = (random.random() - 0.5) * 0.01
                lon_offset = (random.random() - 0.5) * 0.01
                
                new_location = {
                    'lat': base_lat + lat_offset,
                    'lon': base_lon + lon_offset,
                    'accuracy': random.randint(5, 20),
                    'timestamp': datetime.now().isoformat()
                }
                
                self.update_location(new_location)
                time.sleep(10)  # Update every 10 seconds
        
        # Start location updates in background thread
        location_thread = threading.Thread(target=update_location, daemon=True)
        location_thread.start()
    
    def update_location(self, location_data):
        """Update current location and check geofences"""
        self.current_location = location_data
        
        # Add to location history
        self.location_history.append({
            'location': location_data.copy(),
            'timestamp': datetime.now().isoformat()
        })
        
        # Keep only last 100 location points
        if len(self.location_history) > 100:
            self.location_history = self.location_history[-100:]
        
        # Check geofences
        self.check_geofences(location_data)
        
        # Notify callbacks
        for callback in self.location_callbacks:
            try:
                callback(location_data)
            except Exception as e:
                print(f"Location callback error: {e}")
    
    def check_geofences(self, location):
        """Check if current location is within any geofences"""
        current_pos = (location['lat'], location['lon'])
        
        for geofence in self.geofences:
            fence_pos = (geofence['center']['lat'], geofence['center']['lon'])
            distance = geodesic(current_pos, fence_pos).meters
            
            is_inside = distance <= geofence['radius']
            
            # Check for zone entry/exit
            previous_status = getattr(geofence, 'was_inside', False)
            
            if is_inside and not previous_status:
                # Entered zone
                self.on_zone_entry(geofence, location)
            elif not is_inside and previous_status:
                # Exited zone
                self.on_zone_exit(geofence, location)
            
            geofence['was_inside'] = is_inside
    
    def on_zone_entry(self, zone, location):
        """Handle zone entry events"""
        alert = {
            'type': 'zone_entry',
            'zone': zone,
            'location': location,
            'timestamp': datetime.now().isoformat(),
            'message': f"Entered {zone['name']}"
        }
        
        if zone['type'] == 'safe':
            alert['level'] = 'info'
            alert['message'] = f"You are now in safe zone: {zone['name']}"
        elif zone['type'] == 'danger':
            alert['level'] = 'warning'
            alert['message'] = f"⚠️ CAUTION: Entered {zone['name']} - {zone['description']}"
        
        self.alerts.append(alert)
        print(f"Zone Entry Alert: {alert['message']}")
    
    def on_zone_exit(self, zone, location):
        """Handle zone exit events"""
        alert = {
            'type': 'zone_exit',
            'zone': zone,
            'location': location,
            'timestamp': datetime.now().isoformat(),
            'message': f"Exited {zone['name']}"
        }
        
        if zone['type'] == 'safe':
            alert['level'] = 'warning'
            alert['message'] = f"⚠️ You left safe zone: {zone['name']}"
        elif zone['type'] == 'danger':
            alert['level'] = 'info'
            alert['message'] = f"You left danger zone: {zone['name']}"
        
        self.alerts.append(alert)
        print(f"Zone Exit Alert: {alert['message']}")
    
    def check_boundaries(self):
        """Check current boundary status"""
        if not self.current_location:
            return "No location data"
        
        current_pos = (self.current_location['lat'], self.current_location['lon'])
        status = {
            'safe_zones': [],
            'danger_zones': [],
            'overall_status': 'unknown'
        }
        
        for zone in self.geofences:
            zone_pos = (zone['center']['lat'], zone['center']['lon'])
            distance = geodesic(current_pos, zone_pos).meters
            
            if distance <= zone['radius']:
                if zone['type'] == 'safe':
                    status['safe_zones'].append(zone)
                elif zone['type'] == 'danger':
                    status['danger_zones'].append(zone)
        
        # Determine overall status
        if status['danger_zones']:
            status['overall_status'] = 'danger'
        elif status['safe_zones']:
            status['overall_status'] = 'safe'
        else:
            status['overall_status'] = 'neutral'
        
        return status
    
    def add_custom_geofence(self, name, center_lat, center_lon, radius, zone_type='safe'):
        """Add a custom geofence"""
        geofence = {
            'id': f"custom_{len(self.geofences)}",
            'name': name,
            'center': {'lat': center_lat, 'lon': center_lon},
            'radius': radius,
            'type': zone_type,
            'description': f"Custom {zone_type} zone"
        }
        
        self.geofences.append(geofence)
        
        if zone_type == 'safe':
            self.safe_zones.append(geofence)
        else:
            self.danger_zones.append(geofence)
        
        return geofence
    
    def get_nearby_zones(self, radius_km=5):
        """Get zones within specified radius"""
        if not self.current_location:
            return []
        
        current_pos = (self.current_location['lat'], self.current_location['lon'])
        nearby_zones = []
        
        for zone in self.geofences:
            zone_pos = (zone['center']['lat'], zone['center']['lon'])
            distance = geodesic(current_pos, zone_pos).kilometers
            
            if distance <= radius_km:
                zone_info = zone.copy()
                zone_info['distance_km'] = round(distance, 2)
                nearby_zones.append(zone_info)
        
        # Sort by distance
        nearby_zones.sort(key=lambda x: x['distance_km'])
        return nearby_zones
    
    def calculate_risk_score(self):
        """Calculate current location risk score"""
        if not self.current_location:
            return 50  # neutral score
        
        current_pos = (self.current_location['lat'], self.current_location['lon'])
        risk_score = 50  # Start with neutral score
        
        for zone in self.geofences:
            zone_pos = (zone['center']['lat'], zone['center']['lon'])
            distance = geodesic(current_pos, zone_pos).meters
            
            # Calculate influence based on distance
            if distance <= zone['radius']:
                # Inside zone
                if zone['type'] == 'safe':
                    risk_score -= 30
                elif zone['type'] == 'danger':
                    risk_level = zone.get('risk_level', 'medium')
                    if risk_level == 'high':
                        risk_score += 40
                    elif risk_level == 'medium':
                        risk_score += 25
                    else:
                        risk_score += 15
            else:
                # Near zone (within 2x radius)
                influence_distance = zone['radius'] * 2
                if distance <= influence_distance:
                    influence = 1 - (distance / influence_distance)
                    if zone['type'] == 'safe':
                        risk_score -= 10 * influence
                    elif zone['type'] == 'danger':
                        risk_score += 15 * influence
        
        # Clamp between 0 and 100
        return max(0, min(100, int(risk_score)))
    
    def get_evacuation_routes(self):
        """Get evacuation routes to nearest safe zones"""
        if not self.current_location:
            return []
        
        current_pos = (self.current_location['lat'], self.current_location['lon'])
        safe_zone_distances = []
        
        for zone in self.safe_zones:
            zone_pos = (zone['center']['lat'], zone['center']['lon'])
            distance = geodesic(current_pos, zone_pos).meters
            
            safe_zone_distances.append({
                'zone': zone,
                'distance': distance,
                'estimated_time': self.estimate_travel_time(distance)
            })
        
        # Sort by distance
        safe_zone_distances.sort(key=lambda x: x['distance'])
        return safe_zone_distances[:3]  # Return top 3 nearest
    
    def estimate_travel_time(self, distance_meters):
        """Estimate travel time to location"""
        # Assume walking speed of 5 km/h
        walking_speed_ms = 5000 / 3600  # meters per second
        time_seconds = distance_meters / walking_speed_ms
        
        if time_seconds < 60:
            return f"{int(time_seconds)} seconds"
        elif time_seconds < 3600:
            return f"{int(time_seconds / 60)} minutes"
        else:
            return f"{int(time_seconds / 3600)} hours"
    
    def get_location_history(self, hours=24):
        """Get location history for specified hours"""
        cutoff_time = datetime.now() - timedelta(hours=hours)
        
        filtered_history = []
        for entry in self.location_history:
            entry_time = datetime.fromisoformat(entry['timestamp'])
            if entry_time >= cutoff_time:
                filtered_history.append(entry)
        
        return filtered_history
    
    def register_location_callback(self, callback):
        """Register callback for location updates"""
        self.location_callbacks.append(callback)
    
    def get_current_status(self):
        """Get comprehensive current status"""
        boundary_status = self.check_boundaries()
        risk_score = self.calculate_risk_score()
        nearby_zones = self.get_nearby_zones()
        
        return {
            'location': self.current_location,
            'boundary_status': boundary_status,
            'risk_score': risk_score,
            'nearby_zones': nearby_zones,
            'recent_alerts': self.alerts[-5:] if self.alerts else [],
            'is_tracking': self.is_tracking
        }
    
    def stop_tracking(self):
        """Stop location tracking"""
        self.is_tracking = False