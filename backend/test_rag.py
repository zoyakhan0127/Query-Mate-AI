from src.RAG.retriever import retrieve_policy_information

def run_test():
    print("=== Testing RAG Retrieval ===")
    
    # Test Question 1 (Administrative Policy)
    question_1 = "What is the policy for fee late fines?"
    print(f"\nQuestion 1: {question_1}")
    print("Searching...")
    answer_1 = retrieve_policy_information(question_1)
    print(f"Result:\n{answer_1}")
    
    print("-" * 50)
    
    # Test Question 2 (Academic Policy)
    question_2 = "What are the rules for exam attendance eligibility?"
    print(f"\nQuestion 2: {question_2}")
    print("Searching...")
    answer_2 = retrieve_policy_information(question_2)
    print(f"Result:\n{answer_2}")

if __name__ == "__main__":
    run_test()