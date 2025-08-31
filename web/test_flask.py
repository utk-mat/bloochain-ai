#!/usr/bin/env python3
"""
Simple Flask test script to start the BloodChain AI app
"""

import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    print("🚀 Starting BloodChain AI with COMPREHENSIVE AI Features...")
    print("✅ Smart Blood Matching AI")
    print("✅ Predictive Health Insights")
    print("✅ Intelligent Scheduling")
    print("✅ Personalized Reminders")
    print("✅ Emergency Response AI")
    print("✅ Donor Health Analytics")
    print("✅ Blood Demand Forecasting")
    print("✅ Enhanced AI Chatbot")
    print("✅ Blockchain Integration")
    print("✅ Federated Learning")
    print("✅ Homomorphic Encryption")
    print("✅ ECDSA Security")
    
    from app import app
    
    print("\n🌐 Web Interface: http://localhost:5000")
    print("🔗 API Endpoints: /api/ai/*")
    print("📊 Real-time Dashboard with AI Insights")
    print("🔐 Privacy-Preserving AI Training")
    print("⚡ Emergency Response Coordination")
    print("💡 Smart Recommendations Engine")
    print("\n🎯 Starting Flask server...")
    
    app.run(debug=False, host='127.0.0.1', port=5000)
    
except Exception as e:
    print(f"❌ Error starting Flask app: {e}")
    import traceback
    traceback.print_exc()
