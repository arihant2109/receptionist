"""
Command-line interface for local conversation
"""
import argparse
import asyncio
import logging
import sys

from src.local_conversation.conversation_loop import run_local_conversation


def main():
    """Main CLI entry point"""
    parser = argparse.ArgumentParser(
        description="AI Voice Receptionist - Local Conversation Mode"
    )
    parser.add_argument(
        '--log-level',
        default='INFO',
        choices=['DEBUG', 'INFO', 'WARNING', 'ERROR'],
        help='Set logging level'
    )
    
    args = parser.parse_args()
    
    # Configure logging
    logging.basicConfig(
        level=getattr(logging, args.log_level),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    try:
        print("=" * 60)
        print("AI Voice Receptionist - Local Conversation Mode")
        print("=" * 60)
        print("\nStarting conversation...")
        print("Speak naturally. Say 'quit', 'exit', or 'goodbye' to end.\n")
        
        asyncio.run(run_local_conversation())
    except KeyboardInterrupt:
        print("\n\nConversation ended by user.")
        sys.exit(0)
    except Exception as e:
        logging.error(f"Fatal error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
