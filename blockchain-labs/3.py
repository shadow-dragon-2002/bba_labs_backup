def gcd(a, b):
    while b:
        a, b = b, a % b
    return a


def mod_inverse(a, m):
    """Find modular inverse using extended Euclidean algorithm"""
    m0, x0, x1 = m, 0, 1
    if m == 1:
        return 0
    while a > 1:
        q = a // m
        m, a = a % m, m
        x0, x1 = x1 - q * x0, x0
    if x1 < 0:
        x1 += m0
    return x1



try:
    # Input primes and e (one time)
    p = int(input("Enter prime p: "))
    q = int(input("Enter different prime q: "))
    
    if p == q or p < 2 or q < 2:
        print("p and q must be different primes ≥ 2")
        raise SystemExit
    
    n = p * q
    phi = (p - 1) * (q - 1)
    
    print(f"\nn     = {n}")
    print(f"φ(n)  = {phi}")
    
    # Show suggested e values
    common = [3, 5, 7, 17, 257, 65537]
    good_e = [e for e in common if 1 < e < phi and gcd(e, phi) == 1]
    
    print("\nGood choices for e (coprime with φ(n)):")
    if good_e:
        print(", ".join(map(str, good_e)))
        if 65537 in good_e:
            print("   ← 65537 is very common in real RSA")
    else:
        print("(no common small e works – try different primes)")
    
    e = int(input("\nEnter e: "))
    
    if not (1 < e < phi) or gcd(e, phi) != 1:
        print("Invalid e: must be >1, <φ(n) and coprime with φ(n)")
        raise SystemExit
    
    # Compute d
    d = mod_inverse(e, phi)
    print(f"→ d = {d}  (private exponent)")
    
    print("\nKeys ready:")
    print(f"  Public:  (e={e}, n={n})")
    print(f"  Private: (d={d}, n={n})\n")
    
    # One message only
    m = int(input(f"Enter message (number 0 ≤ m < {n}): "))
    
    if not (0 <= m < n):
        print(f"Message must be between 0 and {n-1}")
        raise SystemExit
    
    # Encrypt & Decrypt
    c = pow(m, e, n)
    decrypted = pow(c, d, n)
    
    print("\nResult:")
    print(f"  Original:    {m}\n")
    print(f"  Encrypted:   {c}\n")
    print(f"  Decrypted:   {decrypted}")
    
    
    

except ValueError:
    print("Please enter valid integers.")
except Exception as ex:
    print(f"Error: {ex}")
