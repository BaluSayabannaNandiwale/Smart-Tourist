"""
Demo and Testing Script for Smart Tourist Safety System
Run this to test all components before running the main application
"""

import sys
import os
import time
from datetime import datetime

# Add the modules directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'modules'))

def test_blockchain_system():
    """Test the Blockchain Digital ID system"""
    print("🔗 Testing Blockchain Digital ID System...")
    
    try:
        from modules.blockchain_id import BlockchainIDManager
        
        blockchain_manager = BlockchainIDManager()
        
        # Test user data
        test_user = {
            'name': 'John Tourist',
            'passport': 'AB1234567',
            'nationality': 'USA',
            'emergency_contact': '+1-555-0123'
        }
        
        # Create digital ID
        user_id, digital_id = blockchain_manager.create_digital_id(test_user)
        print(f"  ✅ Digital ID created: {user_id}")
        
        # Verify identity
        is_valid, message = blockchain_manager.verify_identity(user_id)
        print(f"  ✅ Identity verification: {message}")
        
        return True
        
    except Exception as e:
        print(f"  ❌ Blockchain test failed: {e}")
        return False

def test_geo_fencing_system():
    """Test the Geo-Fencing system"""
    print("📍 Testing Geo-Fencing System...")
    
    try:
        from modules.geo_fencing import GeoFencingSystem
        
        geo_system = GeoFencingSystem()
        
        # Test location update
        test_location = {
            'lat': 40.7128,
            'lon': -74.0060,
            'accuracy': 10,
            'timestamp': datetime.now().isoformat()
        }
        
        geo_system.update_location(test_location)
        print(f"  ✅ Location updated successfully")
        
        # Test boundary check
        status = geo_system.check_boundaries()
        overall_status = status.get('overall_status', 'unknown') if isinstance(status, dict) else str(status)
        print(f"  ✅ Boundary status: {overall_status}")
        
        return True
        
    except Exception as e:
        print(f"  ❌ Geo-fencing test failed: {e}")
        return False

def test_ai_detector():
    """Test the AI Incident Detector"""
    print("🤖 Testing AI Incident Detection System...")
    
    try:
        from modules.ai_detector import AIIncidentDetector
        
        ai_detector = AIIncidentDetector()
        
        # Test location anomaly detection
        test_location = {'lat': 40.7128, 'lon': -74.0060}
        anomaly_result = ai_detector.analyze_location_anomaly(test_location)
        print(f"  ✅ Location anomaly analysis: {anomaly_result['risk_level']} risk")
        
        return True
        
    except Exception as e:
        print(f"  ❌ AI detector test failed: {e}")
        return False

def test_emergency_response():
    """Test the Emergency Response System"""
    print("🚨 Testing Emergency Response System...")
    
    try:
        from modules.emergency_response import EmergencyResponseSystem
        
        emergency_system = EmergencyResponseSystem()
        
        # Test emergency alert
        test_location = {'lat': 40.7128, 'lon': -74.0060, 'accuracy': 5}
        test_user = {'user_id': 'test_user', 'name': 'Test User'}
        
        emergency_id = emergency_system.trigger_emergency_alert(
            'medical', test_location, test_user, {'test': True}
        )
        print(f"  ✅ Emergency alert triggered: {emergency_id}")
        
        # Resolve test emergency
        emergency_system.resolve_emergency(emergency_id, "Test completed")
        
        return True
        
    except Exception as e:
        print(f"  ❌ Emergency response test failed: {e}")
        return False

def run_all_tests():
    """Run all system tests"""
    print("🚀 Starting Smart Tourist Safety System Tests...\n")
    
    test_results = {
        'Blockchain System': test_blockchain_system(),
        'Geo-Fencing System': test_geo_fencing_system(),
        'AI Incident Detection': test_ai_detector(),
        'Emergency Response': test_emergency_response()
    }
    
    print("\n" + "="*50)
    print("📊 TEST RESULTS SUMMARY")
    print("="*50)
    
    passed = 0
    total = len(test_results)
    
    for test_name, result in test_results.items():
        status = "✅ PASSED" if result else "❌ FAILED"
        print(f"{test_name:.<30} {status}")
        if result:
            passed += 1
    
    print("="*50)
    print(f"Overall: {passed}/{total} tests passed ({(passed/total)*100:.1f}%)")
    
    if passed == total:
        print("🎉 All systems are working correctly!")
        print("✅ Ready to run the main application with: python main.py")
    else:
        print("⚠️  Some systems need attention before running the main app")
    
    return passed == total

if __name__ == '__main__':
    import sys
    
    # Check for test-only flag for CI/CD
    test_only = '--test-only' in sys.argv or '--headless' in sys.argv
    
    success = run_all_tests()
    
    if success:
        if test_only:
            print("\n✅ All tests passed - CI/CD ready!")
            sys.exit(0)
        else:
            print("\n🏃 Would you like to start the main application? (y/n)")
            try:
                choice = input().lower().strip()
                
                if choice in ['y', 'yes']:
                    print("🚀 Starting Smart Tourist Safety System...")
                    time.sleep(2)
                    
                    # Import and run the main app
                    from main import SmartTouristSafetyApp
                    SmartTouristSafetyApp().run()
            except Exception as e:
                print(f"💡 Run manually with: python main.py")
    else:
        print("\n🔧 Please fix the failing tests before proceeding")
        sys.exit(1)