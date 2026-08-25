import argparse
import asyncio
import sys
from modules.calibrator import Calibrator
from modules.adjuster import Adjuster
from modules.tester import Tester
from modules.setup_utils import setup_resources
from modules.gui import start_gui

async def main():
    parser = argparse.ArgumentParser(description="Voice-First AI Persona System")
    parser.add_argument("command", nargs="?", choices=["setup", "calibrate", "adjust", "test", "gui"], help="Action to perform")
    parser.add_argument("--profile", default="default", help="Profile name")
    parser.add_argument("--persona", default="professional", help="Persona name")
    
    args = parser.parse_args()

    if args.command == "gui" or args.command is None:
        start_gui()

    elif args.command == "setup":
        calibrator = Calibrator()
        calibrator.calibrate(args.profile)
    
    elif args.command == "adjust":
        adjuster = Adjuster()
        adjuster.generate_config(args.profile, args.persona)
        
    elif args.command == "test":
        adjuster = Adjuster()
        try:
            config = adjuster.generate_config(args.profile, args.persona)
        except FileNotFoundError:
            print("Profile not found. Please run 'calibrate' first.")
            return

        tester = Tester(config)
        await tester.start()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nExiting...")
        sys.exit(0)
