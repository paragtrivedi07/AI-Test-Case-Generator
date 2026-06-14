import requests
import time

try:
    requirement = input("Enter Requirement: ")

    prompt = f"""
    Generate 5 QA test cases for:

    {requirement}

    For each test case provide:
    - Test Case ID
    - Scenario
    - Steps
    - Expected Result
    """

    print("\nGenerating Test Cases...\n")

    start = time.time()

    response = requests.post(
        "http://localhost:11434/api/generate",
        json={
            "model": "qwen2.5:3b",
            "prompt": prompt,
            "stream": False
        },
        timeout=300
    )

    print(f"\nTime Taken: {round(time.time()-start,2)} seconds\n")

    print(response.json()["response"])

except Exception as e:
    print("\nERROR:")
    print(e)

input("\nPress Enter to exit...")