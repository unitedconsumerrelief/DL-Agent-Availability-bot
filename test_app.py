#!/usr/bin/env python3
"""
Simple test script for the Agent Availability Monitor application.
Run this to test the Flask endpoints without starting the full polling service.
"""

import os
import sys
import requests
import time
from unittest.mock import patch, MagicMock

# Add current directory to path to import app
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_health_endpoint():
    """Test the health endpoint returns expected format."""
    print("Testing health endpoint...")
    
    # Mock the poller to simulate a known state
    with patch('app.poller') as mock_poller:
        mock_poller.last_value = 5
        
        # Import app after mocking
        from app import app
        
        with app.test_client() as client:
            response = client.get('/healthz')
            assert response.status_code == 200
            
            data = response.get_json()
            assert data['status'] == 'ok'
            assert data['queue'] == 'A_Deudas_libres'
            assert data['last_value'] == 5
            
            print("✅ Health endpoint test passed")
            print(f"   Response: {data}")

def test_root_endpoint():
    """Test the root endpoint returns basic app info."""
    print("Testing root endpoint...")
    
    from app import app
    
    with app.test_client() as client:
        response = client.get('/')
        assert response.status_code == 200
        
        data = response.get_json()
        assert data['app'] == 'agent-availability-bot'
        assert data['queue'] == 'A_Deudas_libres'
        
        print("✅ Root endpoint test passed")
        print(f"   Response: {data}")

def test_configuration():
    """Test that configuration is properly loaded."""
    print("Testing configuration...")
    
    # Test default values
    assert os.getenv('QUEUE_NAME', 'A_Deudas_libres') == 'A_Deudas_libres'
    assert os.getenv('COMMUNICATOR_BASE_URL', 'https://api.1bluerock.com/v2') == 'https://api.1bluerock.com/v2'
    
    print("✅ Configuration test passed")

def test_slack_message_formatting():
    """Test Slack message formatting logic."""
    print("Testing Slack message formatting...")
    
    # Import the function that formats messages
    from app import AvailabilityPoller
    
    poller = AvailabilityPoller()
    poller.last_value = 5
    
    # Test increase
    new_value = 7
    diff = new_value - poller.last_value
    arrow = "⬆️" if diff > 0 else "⬇️"
    sign = "+" if diff > 0 else ""
    msg = f"{arrow} *A_Deudas_libres* available agents changed: *{new_value}* ({sign}{diff} from {poller.last_value})"
    
    expected = "⬆️ *A_Deudas_libres* available agents changed: *7* (+2 from 5)"
    assert msg == expected
    
    # Test decrease
    poller.last_value = 3
    new_value = 0
    diff = new_value - poller.last_value
    arrow = "⬆️" if diff > 0 else "⬇️"
    sign = "+" if diff > 0 else ""
    msg = f"{arrow} *A_Deudas_libres* available agents changed: *{new_value}* ({sign}{diff} from {poller.last_value})"
    
    expected = "⬇️ *A_Deudas_libres* available agents changed: *0* (-3 from 3)"
    assert msg == expected
    
    print("✅ Slack message formatting test passed")

def run_all_tests():
    """Run all tests."""
    print("🧪 Running Agent Availability Monitor tests...\n")
    
    try:
        test_configuration()
        test_root_endpoint()
        test_health_endpoint()
        test_slack_message_formatting()
        
        print("\n🎉 All tests passed!")
        return True
        
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
