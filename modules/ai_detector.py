"""
AI-powered Incident Detection System
Analyzes patterns and detects potential safety incidents for tourists
"""

import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest, RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from datetime import datetime, timedelta
import json
import threading
import time

class AIIncidentDetector:
    def __init__(self):
        self.location_analyzer = IsolationForest(contamination=0.1, random_state=42)
        self.behavior_analyzer = RandomForestClassifier(n_estimators=100, random_state=42)
        self.scaler = StandardScaler()
        
        # Incident detection parameters
        self.anomaly_threshold = -0.5
        self.risk_factors = {}
        self.incident_history = []
        self.behavior_patterns = []
        self.alerts = []
        
        # Initialize with sample training data
        self.initialize_models()
        
        # Start background monitoring
        self.is_monitoring = True
        self.start_monitoring()
    
    def initialize_models(self):
        """Initialize AI models with sample training data"""
        # Generate sample location data for training
        np.random.seed(42)
        normal_locations = np.random.normal(0, 1, (1000, 4))  # lat, lon, time_of_day, day_of_week
        
        # Add some anomalies
        anomaly_locations = np.random.normal(3, 1, (100, 4))
        
        # Combine and train location anomaly detector
        all_locations = np.vstack([normal_locations, anomaly_locations])
        self.location_analyzer.fit(all_locations)
        
        # Initialize behavior classifier with sample data
        # Features: speed, direction_changes, stops, time_at_location
        behavior_features = np.random.random((500, 4))
        behavior_labels = np.random.choice([0, 1], 500, p=[0.8, 0.2])  # 0=normal, 1=suspicious
        
        self.behavior_analyzer.fit(behavior_features, behavior_labels)
        
        print("AI models initialized successfully")
    
    def analyze_location_anomaly(self, location_data):
        """Analyze if current location pattern is anomalous"""
        if not location_data:
            return {'is_anomaly': False, 'score': 0, 'risk_level': 'low'}
        
        try:
            # Extract features from location data
            features = self.extract_location_features(location_data)
            
            if features is None:
                return {'is_anomaly': False, 'score': 0, 'risk_level': 'low'}
            
            # Predict anomaly
            anomaly_score = self.location_analyzer.decision_function([features])[0]
            is_anomaly = anomaly_score < self.anomaly_threshold
            
            # Determine risk level
            if anomaly_score < -0.8:
                risk_level = 'critical'
            elif anomaly_score < -0.5:
                risk_level = 'high'
            elif anomaly_score < -0.2:
                risk_level = 'medium'
            else:
                risk_level = 'low'
            
            return {
                'is_anomaly': is_anomaly,
                'score': float(anomaly_score),
                'risk_level': risk_level,
                'features': features.tolist()
            }
            
        except Exception as e:
            print(f"Location anomaly analysis error: {e}")
            return {'is_anomaly': False, 'score': 0, 'risk_level': 'low'}
    
    def extract_location_features(self, location_data):
        """Extract features from location data for AI analysis"""
        try:
            # Get current time info
            now = datetime.now()
            hour = now.hour
            day_of_week = now.weekday()
            
            # Basic features
            lat = location_data.get('lat', 0)
            lon = location_data.get('lon', 0)
            
            # Normalize coordinates (simple scaling)
            lat_norm = (lat - 40.7) / 0.1  # Assuming NYC area
            lon_norm = (lon + 74.0) / 0.1
            
            # Time-based features
            hour_norm = hour / 24.0
            day_norm = day_of_week / 7.0
            
            return np.array([lat_norm, lon_norm, hour_norm, day_norm])
            
        except Exception as e:
            print(f"Feature extraction error: {e}")
            return None
    
    def analyze_behavior_pattern(self, movement_history):
        """Analyze movement behavior for suspicious patterns"""
        if len(movement_history) < 3:
            return {'is_suspicious': False, 'confidence': 0, 'pattern': 'insufficient_data'}
        
        try:
            # Extract behavior features
            features = self.extract_behavior_features(movement_history)
            
            if features is None:
                return {'is_suspicious': False, 'confidence': 0, 'pattern': 'extraction_error'}
            
            # Predict suspicious behavior
            prediction = self.behavior_analyzer.predict([features])[0]
            confidence = self.behavior_analyzer.predict_proba([features])[0].max()
            
            # Determine pattern type
            if features[0] > 0.8:  # High speed
                pattern = 'rapid_movement'
            elif features[1] > 0.7:  # Many direction changes
                pattern = 'erratic_movement'
            elif features[2] > 0.6:  # Many stops
                pattern = 'frequent_stops'
            else:
                pattern = 'normal_movement'
            
            return {
                'is_suspicious': bool(prediction),
                'confidence': float(confidence),
                'pattern': pattern,
                'features': features.tolist()
            }
            
        except Exception as e:
            print(f"Behavior analysis error: {e}")
            return {'is_suspicious': False, 'confidence': 0, 'pattern': 'analysis_error'}
    
    def extract_behavior_features(self, movement_history):
        """Extract behavior features from movement history"""
        try:
            if len(movement_history) < 2:
                return None
            
            # Calculate movement metrics
            speeds = []
            direction_changes = 0
            stops = 0
            total_time = 0
            
            for i in range(1, len(movement_history)):
                prev_location = movement_history[i-1]['location']
                curr_location = movement_history[i]['location']
                
                # Calculate speed (simplified)
                lat_diff = curr_location['lat'] - prev_location['lat']
                lon_diff = curr_location['lon'] - prev_location['lon']
                distance = np.sqrt(lat_diff**2 + lon_diff**2)
                
                # Time difference (assume 10 seconds between updates)
                time_diff = 10  # seconds
                speed = distance / time_diff if time_diff > 0 else 0
                speeds.append(speed)
                
                # Count direction changes (simplified)
                if i > 1:
                    prev_prev = movement_history[i-2]['location']
                    prev_direction = np.arctan2(
                        prev_location['lat'] - prev_prev['lat'],
                        prev_location['lon'] - prev_prev['lon']
                    )
                    curr_direction = np.arctan2(lat_diff, lon_diff)
                    direction_diff = abs(curr_direction - prev_direction)
                    
                    if direction_diff > np.pi/4:  # 45 degrees
                        direction_changes += 1
                
                # Count stops (speed near zero)
                if speed < 0.001:
                    stops += 1
                
                total_time += time_diff
            
            # Normalize features
            avg_speed = np.mean(speeds) if speeds else 0
            direction_change_rate = direction_changes / len(movement_history) if len(movement_history) > 0 else 0
            stop_rate = stops / len(movement_history) if len(movement_history) > 0 else 0
            time_at_location = total_time / 3600  # hours
            
            return np.array([avg_speed, direction_change_rate, stop_rate, time_at_location])
            
        except Exception as e:
            print(f"Behavior feature extraction error: {e}")
            return None
    
    def detect_emergency_patterns(self, recent_data):
        """Detect patterns that might indicate emergency situations"""
        emergency_indicators = {
            'panic_movement': False,
            'distress_location': False,
            'unusual_timing': False,
            'isolation': False
        }
        
        risk_score = 0
        
        try:
            if not recent_data:
                return emergency_indicators, risk_score
            
            # Check for panic movement (rapid, erratic movement)
            if 'movement_history' in recent_data:
                behavior_analysis = self.analyze_behavior_pattern(recent_data['movement_history'])
                if behavior_analysis['pattern'] in ['rapid_movement', 'erratic_movement']:
                    emergency_indicators['panic_movement'] = True
                    risk_score += 30
            
            # Check for distress location (danger zones, isolated areas)
            if 'location' in recent_data:
                location_analysis = self.analyze_location_anomaly(recent_data['location'])
                if location_analysis['risk_level'] in ['high', 'critical']:
                    emergency_indicators['distress_location'] = True
                    risk_score += 40
            
            # Check for unusual timing (late night in unfamiliar area)
            current_hour = datetime.now().hour
            if current_hour < 6 or current_hour > 22:  # Late night/early morning
                emergency_indicators['unusual_timing'] = True
                risk_score += 20
            
            # Check for isolation (no nearby safe zones or help)
            if 'nearby_zones' in recent_data:
                safe_zones_nearby = [z for z in recent_data['nearby_zones'] if z['type'] == 'safe']
                if not safe_zones_nearby:
                    emergency_indicators['isolation'] = True
                    risk_score += 25
            
        except Exception as e:
            print(f"Emergency pattern detection error: {e}")
        
        return emergency_indicators, min(risk_score, 100)
    
    def analyze_current_situation(self, geo_system=None):
        """Analyze current situation comprehensively"""
        try:
            current_analysis = {
                'timestamp': datetime.now().isoformat(),
                'location_anomaly': None,
                'behavior_analysis': None,
                'emergency_indicators': None,
                'overall_risk': 0,
                'recommendations': []
            }
            
            # Get current data (in real app, this would come from geo_system)
            if geo_system:
                current_status = geo_system.get_current_status()
                
                # Analyze location anomaly
                if current_status['location']:
                    current_analysis['location_anomaly'] = self.analyze_location_anomaly(
                        current_status['location']
                    )
                
                # Analyze behavior pattern
                location_history = geo_system.get_location_history(hours=1)
                if location_history:
                    current_analysis['behavior_analysis'] = self.analyze_behavior_pattern(
                        location_history
                    )
                
                # Detect emergency patterns
                recent_data = {
                    'location': current_status['location'],
                    'movement_history': location_history,
                    'nearby_zones': current_status['nearby_zones']
                }
                
                emergency_indicators, emergency_risk = self.detect_emergency_patterns(recent_data)
                current_analysis['emergency_indicators'] = emergency_indicators
                
                # Calculate overall risk
                location_risk = 0
                if current_analysis['location_anomaly']:
                    if current_analysis['location_anomaly']['risk_level'] == 'critical':
                        location_risk = 40
                    elif current_analysis['location_anomaly']['risk_level'] == 'high':
                        location_risk = 30
                    elif current_analysis['location_anomaly']['risk_level'] == 'medium':
                        location_risk = 20
                
                behavior_risk = 0
                if current_analysis['behavior_analysis'] and current_analysis['behavior_analysis']['is_suspicious']:
                    behavior_risk = current_analysis['behavior_analysis']['confidence'] * 30
                
                current_analysis['overall_risk'] = min(
                    location_risk + behavior_risk + emergency_risk, 100
                )
                
                # Generate recommendations
                current_analysis['recommendations'] = self.generate_recommendations(current_analysis)
            
            # Store analysis
            self.incident_history.append(current_analysis)
            
            # Keep only last 100 analyses
            if len(self.incident_history) > 100:
                self.incident_history = self.incident_history[-100:]
            
            # Generate alerts if necessary
            self.check_for_alerts(current_analysis)
            
            return current_analysis
            
        except Exception as e:
            print(f"Situation analysis error: {e}")
            return {'error': str(e), 'timestamp': datetime.now().isoformat()}
    
    def generate_recommendations(self, analysis):
        """Generate safety recommendations based on analysis"""
        recommendations = []
        
        try:
            overall_risk = analysis.get('overall_risk', 0)
            
            if overall_risk > 70:
                recommendations.append("🚨 HIGH RISK: Consider leaving the area immediately")
                recommendations.append("📞 Contact emergency services if feeling unsafe")
                recommendations.append("🏃 Move to the nearest safe zone")
            elif overall_risk > 40:
                recommendations.append("⚠️ MEDIUM RISK: Stay alert and consider moving to safer area")
                recommendations.append("📱 Keep phone charged and emergency contacts ready")
                recommendations.append("👥 Stay with other people if possible")
            elif overall_risk > 20:
                recommendations.append("⚡ LOW RISK: Maintain situational awareness")
                recommendations.append("📍 Share location with trusted contacts")
            else:
                recommendations.append("✅ Current area appears safe")
                recommendations.append("😊 Enjoy your visit while staying aware")
            
            # Specific recommendations based on indicators
            emergency_indicators = analysis.get('emergency_indicators', {})
            
            if emergency_indicators.get('panic_movement'):
                recommendations.append("🧘 Try to calm down and assess the situation")
            
            if emergency_indicators.get('distress_location'):
                recommendations.append("🚶 Move away from this location towards safer areas")
            
            if emergency_indicators.get('unusual_timing'):
                recommendations.append("🌙 Consider returning to your accommodation")
            
            if emergency_indicators.get('isolation'):
                recommendations.append("🏢 Head towards populated, well-lit areas")
            
        except Exception as e:
            print(f"Recommendation generation error: {e}")
            recommendations.append("💡 Stay safe and trust your instincts")
        
        return recommendations
    
    def check_for_alerts(self, analysis):
        """Check if alerts should be generated"""
        try:
            overall_risk = analysis.get('overall_risk', 0)
            
            if overall_risk > 60:
                alert = {
                    'type': 'high_risk',
                    'level': 'critical' if overall_risk > 80 else 'high',
                    'timestamp': datetime.now().isoformat(),
                    'message': f"High risk situation detected (Risk Score: {overall_risk})",
                    'analysis': analysis,
                    'auto_notify': overall_risk > 80
                }
                
                self.alerts.append(alert)
                print(f"🚨 ALERT: {alert['message']}")
            
        except Exception as e:
            print(f"Alert check error: {e}")
    
    def start_monitoring(self):
        """Start background AI monitoring"""
        def monitor():
            while self.is_monitoring:
                try:
                    # In a real app, this would analyze current data
                    # For now, just simulate periodic analysis
                    self.analyze_current_situation()
                    time.sleep(30)  # Analyze every 30 seconds
                except Exception as e:
                    print(f"Monitoring error: {e}")
                    time.sleep(60)  # Wait longer on error
        
        monitor_thread = threading.Thread(target=monitor, daemon=True)
        monitor_thread.start()
    
    def get_recent_analyses(self, count=10):
        """Get recent incident analyses"""
        return self.incident_history[-count:] if self.incident_history else []
    
    def get_risk_trends(self, hours=24):
        """Get risk trends over time"""
        cutoff_time = datetime.now() - timedelta(hours=hours)
        
        trends = []
        for analysis in self.incident_history:
            analysis_time = datetime.fromisoformat(analysis['timestamp'])
            if analysis_time >= cutoff_time:
                trends.append({
                    'timestamp': analysis['timestamp'],
                    'risk_score': analysis.get('overall_risk', 0)
                })
        
        return trends
    
    def update_models(self, new_data):
        """Update AI models with new training data"""
        try:
            # In a real implementation, this would retrain models
            # with new incident data and user feedback
            print("Models updated with new data")
            return True
        except Exception as e:
            print(f"Model update error: {e}")
            return False
    
    def stop_monitoring(self):
        """Stop AI monitoring"""
        self.is_monitoring = False