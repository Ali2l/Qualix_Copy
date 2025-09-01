#!/usr/bin/env python3
"""
Quick Firestore seeding script using the SeedService.

This is a simplified version that uses the SeedService class
for seeding Firestore collections.

Usage:
    cd backend
    python -m scripts.quick_seed
"""

import asyncio
import sys
import os

# Add the app directory to Python path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from app.services.seed_service import SeedService
from app.middleware.auth_middleware import initialize_firebase


async def main():
    """Main function to run the quick seeding process."""
    print("🌱 Quick Firestore Seeding")
    print("=" * 30)
    
    try:
        # Initialize Firebase
        initialize_firebase()
        print("✓ Firebase initialized")
        
        # Create seed service
        seed_service = SeedService()
        
        # Seed all collections
        print("\n📝 Seeding collections...")
        results = await seed_service.seed_all_collections()
        
        # Display results
        print("\n📊 Results:")
        for collection, success in results.items():
            status = "✓" if success else "✗"
            print(f"{status} {collection}")
        
        # Show stats
        print("\n📈 Collection Stats:")
        stats = await seed_service.get_collection_stats()
        for collection, count in stats.items():
            print(f"  {collection}: {count} documents")
        
        success_count = sum(1 for success in results.values() if success)
        total_count = len(results)
        
        if success_count == total_count:
            print(f"\n🎉 All {total_count} collections seeded successfully!")
        else:
            print(f"\n⚠️  {success_count}/{total_count} collections seeded")
            
    except Exception as e:
        print(f"❌ Error during seeding: {e}")
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())