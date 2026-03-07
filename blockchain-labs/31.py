#!/usr/bin/env python3
"""
DIDKit example: Generate Ed25519 key and create a did:key
Works with current didkit Python package (as of 2025–2026)
"""

import didkit
import asyncio
import json


async def create_did():
    print("Generating Ed25519 key pair...")
    
    # Correct function name (camelCase)
    key_jwk = didkit.generateEd25519Key()
    
    print("Generated JWK (private key):")
    print(json.dumps(json.loads(key_jwk), indent=2))
    
    # Create did:key from the JWK
    did = didkit.keyToDid("key", key_jwk)
    print(f"\nGenerated DID:key:")
    print(did)
    
    # Optional: Get the verification method (also camelCase)
    verification_method = await didkit.keyToVerificationMethod("key", key_jwk)
    print("\nVerification Method:")
    print(verification_method)
    
    return did, key_jwk


async def main():
    print("=== DIDKit did:key Demo ===\n")
    try:
        did, key = await create_did()
        print("\n" + "="*50)
        print("Success!")
        print(f"DID          : {did}")
        print(f"Private key  : (shown above – keep secret!)")
        print("="*50)
        
        # Optional: suggestion for next steps
        print("\nNext steps you might want to try:")
        print("  • Issue a Verifiable Credential")
        print("  • Create a DID document")
        print("  • Verify a signature")
        
    except Exception as e:
        print(f"\nError occurred: {type(e).__name__}")
        print(str(e))
        print("\nCommon fixes:")
        print("  • pip install --upgrade didkit")
        print("  • Try Python 3.10–3.12 (3.13 may have compatibility issues)")
        print("  • Check https://github.com/spruceid/didkit/issues for Windows crashes")


if __name__ == "__main__":
    asyncio.run(main())