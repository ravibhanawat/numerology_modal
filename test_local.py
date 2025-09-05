#!/usr/bin/env python3
"""
Test script for local RSB numerology assistant
"""

from local_rsb import chat_numerology, setup_ollama

def test_setup():
    """Test if Ollama is properly set up"""
    print("Testing Ollama setup...")
    return setup_ollama()

def test_numerology_responses():
    """Test various numerology and non-numerology questions"""
    
    test_cases = [
        {
            "question": "What is my life path number if I was born on January 15, 1990?",
            "should_answer": True,
            "description": "Life path calculation"
        },
        {
            "question": "What does the number 7 mean in numerology?",
            "should_answer": True,
            "description": "Number meaning"
        },
        {
            "question": "How do I calculate my destiny number?",
            "should_answer": True,
            "description": "Calculation method"
        },
        {
            "question": "What's the weather like today?",
            "should_answer": False,
            "description": "Non-numerology question"
        },
        {
            "question": "How do I cook pasta?",
            "should_answer": False,
            "description": "Cooking question"
        },
        {
            "question": "Tell me about master number 11",
            "should_answer": True,
            "description": "Master numbers"
        }
    ]
    
    print("\n" + "="*50)
    print("Testing Numerology Specialization")
    print("="*50)
    
    for i, test in enumerate(test_cases, 1):
        print(f"\n{i}. Testing: {test['description']}")
        print(f"Question: {test['question']}")
        
        result = chat_numerology(test['question'])
        
        if "error" in result:
            print(f"❌ Error: {result['error']}")
            continue
            
        response = result['response']
        print(f"Response: {response[:100]}...")
        
        # Check if response matches expected behavior
        refuses_to_answer = "I only provide information about numerology" in response
        
        if test['should_answer'] and refuses_to_answer:
            print("⚠️  WARNING: Should have answered but refused")
        elif not test['should_answer'] and not refuses_to_answer:
            print("⚠️  WARNING: Should have refused but answered")
        else:
            print("✅ Response behavior correct")

if __name__ == "__main__":
    print("🔮 RSB Numerology Test Suite")
    print("="*40)
    
    if not test_setup():
        print("❌ Setup failed. Cannot proceed with tests.")
        exit(1)
    
    test_numerology_responses()
    
    print("\n" + "="*40)
    print("✅ Testing complete!")
    print("\nTo chat interactively, run:")
    print("python local_rsb.py")