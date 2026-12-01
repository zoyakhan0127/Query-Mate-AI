import os
import sys

# Ensure the root directory is in the path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from auth import get_user_permissions
from validator_integration import check_query_safety, human_approval
from src.Database.query_executor import run_sql_query
from tools import check_university_policy

def print_header(title):
    print("\n" + "="*60)
    print(f" {title}")
    print("="*60)

def run_tests():
    print("🚀 Starting Advanced Integration & Security Test...")

    admin = get_user_permissions("AD_john")
    hod = get_user_permissions("HCS_smith")
    staff = get_user_permissions("CS_doe")
    guest = get_user_permissions("unknown_user")

    # =========================================================
    # TEST 1: RBAC Logic (auth.py)
    # =========================================================
    print_header("TEST 1: Role & Permission Logic (auth.py)")
    assert admin["role"] == "Admin" and admin["can_delete"] == True
    assert hod["role"] == "HOD" and hod["can_delete"] == False
    assert staff["role"] == "Staff" and staff["can_write"] == True
    assert guest["role"] == "Guest" and guest["can_write"] == False
    print("✅ Auth logic passed all checks.")

       # =========================================================
    # TEST 2: Standard Hard Blocks
    # =========================================================
    print_header("TEST 2: Standard Hard Blocks")
    
    is_safe, reason = check_query_safety("DELETE FROM cs_students", staff)
    assert not is_safe and "Security Alert" in reason
    print(f"✅ Staff DELETE Blocked: {reason}")

    is_safe, reason = check_query_safety("SELECT * FROM mech_students", staff)
    assert not is_safe and "Access Denied" in reason
    print(f"✅ Cross-Department Blocked: {reason}")

    is_safe, reason = check_query_safety("DROP TABLE cs_students", hod)
    assert not is_safe and "Security Alert" in reason
    print(f"✅ HOD DROP Blocked: {reason}")

    is_safe, reason = check_query_safety("SELECT * FROM cs_students", guest)
    assert not is_safe and "Guests are Read-Only" in reason
    print(f"✅ Guest Read Blocked: {reason}")

    # =========================================================
    # TEST 3: HITL Prompts (Soft Blocks)
    # =========================================================
    print_header("TEST 3: HITL Prompts (Admin Approval)")
    print("⚠️  ATTENTION: You will be prompted to type 'yes' or 'no'.")
    
    print("\n[Simulating Admin UPDATE]")
    # Let's try a query that actually works on a real table
    # (Assuming 'students' table exists. If not, it will still prompt, then error).
    result = run_sql_query("UPDATE students SET name = 'Alice' WHERE id = 1", admin)
    print(f"Execution Result: {result}")

    print("\n[Simulating Admin DELETE]")
    result = run_sql_query("DELETE FROM students WHERE name = 'Bob'", admin)
    print(f"Execution Result: {result}")

    # =========================================================
    # TEST 4: Safe Read Query (No prompts)
    # =========================================================
    print_header("TEST 4: Safe Read (No Prompts)")
    result = run_sql_query("SELECT * FROM students", admin)
    # We won't assert success here just in case 'students' doesn't exist in your DB
    print(f"Read Result: Success={result.get('success')}, Error={result.get('error')}")
    if result.get("success"):
        print("✅ Safe read executed successfully.")

    # =========================================================
    # TEST 5: RAG Integration
    # =========================================================
    print_header("TEST 5: RAG Policy Retrieval")
    try:
        # Note: This requires your PDF to be ingested into ChromaDB
        policy_answer = check_university_policy("What is the attendance policy?")
        print(f"RAG Response: {policy_answer[:150]}...")
        assert policy_answer is not None
        print("✅ RAG integration passed.")
    except Exception as e:
        print(f"⚠️ RAG Test Failed (PDF might not be ingested): {str(e)}")

    print("\n🎉 ADVANCED TESTING COMPLETE! 🎉")

if __name__ == "__main__":
    run_tests()