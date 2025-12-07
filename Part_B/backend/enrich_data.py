"""
Script to enrich educational content from open sources
Run this to fetch real educational data from Wikipedia and other sources
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.append(str(Path(__file__).parent))

from services.data_enrichment import create_enriched_dataset

if __name__ == '__main__':
    print("="*60)
    print("Elimu Hub - Data Enrichment from Open Sources")
    print("="*60)
    print("\nThis script will fetch educational content from Wikipedia")
    print("and other open sources to enrich the knowledge base.\n")
    
    try:
        enriched_content = create_enriched_dataset()
        print(f"\n✅ Successfully enriched dataset!")
        print(f"   Total resources: {len(enriched_content)}")
        print(f"   Data saved to: data/educational_content.json")
    except Exception as e:
        print(f"\n❌ Error during enrichment: {e}")
        print("\nNote: Make sure you have installed:")
        print("   pip install wikipedia beautifulsoup4 requests")
        sys.exit(1)





















