#!/usr/bin/env python3
"""Quick test script to verify OpenAI API key is working."""

import os
import sys
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def test_openai_key():
    api_key = os.getenv("OPENAI_API_KEY", "")
    
    print("=" * 60)
    print("🔑 API KEY CHECK")
    print("=" * 60)
    
    # Check if key exists
    if not api_key:
        print("❌ OPENAI_API_KEY is not set in .env file")
        return False
    
    # Check key format
    if api_key.startswith("sk-"):
        print(f"✅ Key format looks correct: {api_key[:12]}...{api_key[-4:]}")
    elif api_key.startswith("AIza"):
        print(f"❌ This is a GOOGLE API key, not OpenAI: {api_key[:12]}...")
        print("   OpenAI keys start with 'sk-'")
        return False
    else:
        print(f"⚠️  Unusual key format: {api_key[:12]}...")
    
    # Test actual API call
    print("\n📤 Testing API connection...")
    
    try:
        from openai import OpenAI
        client = OpenAI(api_key=api_key)
        
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",  # Use cheaper model for test
            messages=[{"role": "user", "content": "Say 'API key is working!' in exactly those words."}],
            max_tokens=20
        )
        
        result = response.choices[0].message.content
        print(f"✅ API Response: {result}")
        print("\n🎉 SUCCESS! Your OpenAI API key is working correctly!")
        return True
        
    except Exception as e:
        print(f"❌ API Error: {type(e).__name__}")
        print(f"   {str(e)}")
        return False

if __name__ == "__main__":
    print()
    success = test_openai_key()
    print("=" * 60)
    sys.exit(0 if success else 1)



