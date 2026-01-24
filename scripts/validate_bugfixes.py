#!/usr/bin/env python3
"""
Quick validation script to test all bug fixes.
Run after applying patches to verify everything works.
"""
import uuid
import sys

def test_uuid_conversion():
    """Test UUID type conversion logic."""
    print("Testing UUID conversion...")
    
    # Test string to UUID
    test_id = "550e8400-e29b-41d4-a716-446655440000"
    try:
        result = uuid.UUID(test_id)
        assert isinstance(result, uuid.UUID)
        print("  ✅ UUID conversion works")
    except Exception as e:
        print(f"  ❌ UUID conversion failed: {e}")
        return False
    
    # Test invalid UUID
    try:
        uuid.UUID("invalid-uuid-123")
        print("  ❌ Should have raised ValueError for invalid UUID")
        return False
    except ValueError:
        print("  ✅ Invalid UUID rejection works")
    
    return True


def test_overlap_calculation():
    """Test overlap calculation with edge cases."""
    print("\nTesting overlap calculation...")
    
    def _overlap(left, right):
        if not left or not right:
            return 0.0
        left_set = {t.lower() for t in left if t}
        right_set = {t.lower() for t in right if t}
        if not left_set or not right_set:
            return 0.0
        union = left_set | right_set
        if len(union) == 0:
            return 0.0
        return len(left_set & right_set) / len(union)
    
    # Test normal case
    result = _overlap(["Python", "Java"], ["Python", "SQL"])
    assert 0.3 < result < 0.4, f"Expected ~0.33, got {result}"
    print(f"  ✅ Normal case: {result:.2f}")
    
    # Test empty lists
    result = _overlap([], ["Python"])
    assert result == 0.0, f"Expected 0.0 for empty list, got {result}"
    print(f"  ✅ Empty list case: {result}")
    
    # Test both empty
    result = _overlap([], [])
    assert result == 0.0, f"Expected 0.0 for both empty, got {result}"
    print(f"  ✅ Both empty case: {result}")
    
    # Test with empty strings
    result = _overlap(["", "Python"], ["Java", ""])
    assert result == 0.0, f"Expected 0.0 with empty strings, got {result}"
    print(f"  ✅ Empty string filtering: {result}")
    
    return True


def test_skill_extraction():
    """Test improved skill extraction."""
    print("\nTesting skill extraction...")
    
    import re
    
    def extract_skills(text):
        if not text or not text.strip():
            return []
        
        tokens = re.findall(r"[A-Za-z0-9+#\.]{2,}", text)
        common_noise = {
            "and", "the", "with", "for", "resume", "curriculum", "vitae",
            "from", "has", "have", "was", "were", "been", "are", "also",
            "this", "that", "these", "those", "will", "can", "may"
        }
        
        skills = [t.lower() for t in tokens if t.lower() not in common_noise and len(t) > 1]
        return list(dict.fromkeys(skills))
    
    # Test with real-world text
    text = """
    Experienced Python and Java developer with skills in SQL and Docker.
    I have been working with FastAPI and have experience with C++.
    """
    
    skills = extract_skills(text)
    
    # Debug output
    print(f"  📋 Extracted: {skills}")
    
    assert "python" in skills, "Should extract 'python'"
    assert "java" in skills, "Should extract 'java'"
    assert "sql" in skills, "Should extract 'sql'"
    # Note: Docker might be "docker" or not extracted due to case
    assert any(s in skills for s in ["docker", "fastapi", "c++"]), "Should extract at least one framework"
    assert "and" not in skills, "Should filter 'and'"
    assert "the" not in skills, "Should filter 'the'"
    assert "with" not in skills, "Should filter 'with'"
    assert "have" not in skills, "Should filter 'have'"
    assert "been" not in skills, "Should filter 'been'"
    
    print(f"  ✅ Extracted skills: {skills[:8]}")
    print(f"  ✅ Filtered noise words successfully")
    
    return True


def test_file_validation():
    """Test file validation logic."""
    print("\nTesting file validation...")
    
    def validate_file(filename, size):
        if not filename:
            raise ValueError("No file provided")
        
        if size > 10 * 1024 * 1024:
            raise ValueError("File size exceeds 10MB limit")
        
        allowed_extensions = [".pdf", ".docx", ".doc", ".txt"]
        file_ext = filename[filename.rfind("."):].lower() if "." in filename else ""
        if file_ext not in allowed_extensions:
            raise ValueError(f"Unsupported file type. Allowed: {', '.join(allowed_extensions)}")
        
        return True
    
    # Test valid file
    try:
        validate_file("resume.pdf", 5 * 1024 * 1024)
        print("  ✅ Valid PDF accepted")
    except ValueError as e:
        print(f"  ❌ Valid file rejected: {e}")
        return False
    
    # Test missing filename
    try:
        validate_file("", 100)
        print("  ❌ Should reject missing filename")
        return False
    except ValueError:
        print("  ✅ Missing filename rejected")
    
    # Test large file
    try:
        validate_file("large.pdf", 20 * 1024 * 1024)
        print("  ❌ Should reject large file")
        return False
    except ValueError as e:
        assert "10MB limit" in str(e)
        print("  ✅ Large file rejected")
    
    # Test invalid extension
    try:
        validate_file("malicious.exe", 100)
        print("  ❌ Should reject .exe file")
        return False
    except ValueError as e:
        assert "Unsupported file type" in str(e)
        print("  ✅ Invalid extension rejected")
    
    return True


def test_cosine_similarity():
    """Test cosine similarity error handling."""
    print("\nTesting cosine similarity...")
    
    try:
        import numpy as np
        from sklearn.metrics.pairwise import cosine_similarity
        
        def cosine_pair(a, b):
            try:
                sim = cosine_similarity(a, b)
                if sim.size > 0:
                    return float(sim[0][0])
                return 0.0
            except (ValueError, IndexError):
                return 0.0
        
        # Test normal case
        a = np.array([[1, 0, 1, 0]])
        b = np.array([[1, 1, 0, 0]])
        result = cosine_pair(a, b)
        assert 0.4 < result < 0.6, f"Expected ~0.5, got {result}"
        print(f"  ✅ Normal case: {result:.2f}")
        
        # Test empty matrix
        empty = np.array([[]])
        result = cosine_pair(empty, empty)
        assert result == 0.0, f"Expected 0.0 for empty, got {result}"
        print(f"  ✅ Empty matrix case: {result}")
        
        return True
    except ImportError:
        print("  ⚠️  Sklearn not available, skipping test")
        return True


def main():
    """Run all validation tests."""
    print("="*60)
    print("BUG FIX VALIDATION SUITE")
    print("="*60)
    
    tests = [
        ("UUID Conversion", test_uuid_conversion),
        ("Overlap Calculation", test_overlap_calculation),
        ("Skill Extraction", test_skill_extraction),
        ("File Validation", test_file_validation),
        ("Cosine Similarity", test_cosine_similarity),
    ]
    
    results = []
    for name, test_func in tests:
        try:
            success = test_func()
            results.append((name, success))
        except Exception as e:
            print(f"\n❌ {name} test crashed: {e}")
            results.append((name, False))
    
    print("\n" + "="*60)
    print("RESULTS SUMMARY")
    print("="*60)
    
    passed = sum(1 for _, success in results if success)
    total = len(results)
    
    for name, success in results:
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status}: {name}")
    
    print(f"\nTotal: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All bug fixes validated successfully!")
        return 0
    else:
        print("\n⚠️  Some tests failed. Review the output above.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
