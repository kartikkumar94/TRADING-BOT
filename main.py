import os
import argparse
from dotenv import load_dotenv
from api_client import BinanceFuturesClient

def print_summary(args):
    """Prints a clear summary of the user's order request."""
    print("\n" + "="*40)
    print("📋 ORDER REQUEST SUMMARY")
    print("="*40)
    print(f"Symbol   : {args.symbol.upper()}")
    print(f"Side     : {args.side.upper()}")
    print(f"Type     : {args.type.upper()}")
    print(f"Quantity : {args.quantity}")
    if args.type.upper() == 'LIMIT':
        print(f"Price    : {args.price}")
    print("="*40)

def print_response(response: dict):
    """Prints the relevant fields from the Binance API response."""
    print("\n✅ ORDER SUCCESSFUL")
    print("-" * 40)
    print(f"Order ID     : {response.get('orderId')}")
    print(f"Status       : {response.get('status')}")
    print(f"Executed Qty : {response.get('executedQty')}")
    print(f"Avg Price    : {response.get('avgPrice', 'N/A')}")
    print("-" * 40 + "\n")

def main():
    # Setup CLI Argument Parsing
    parser = argparse.ArgumentParser(description="Binance Futures Testnet Trading Bot")
    
    parser.add_argument("--symbol", type=str, required=True, help="Trading pair symbol (e.g., BTCUSDT)")
    parser.add_argument("--side", type=str, choices=["BUY", "SELL"], required=True, help="Order side: BUY or SELL")
    parser.add_argument("--type", type=str, choices=["MARKET", "LIMIT"], required=True, help="Order type: MARKET or LIMIT")
    parser.add_argument("--quantity", type=float, required=True, help="Amount of the asset to trade")
    parser.add_argument("--price", type=float, help="Price of the asset (Required for LIMIT orders)")

    args = parser.parse_args()

    # CLI Validation
    if args.type == "LIMIT" and args.price is None:
        parser.error("--price is required when --type is LIMIT")

    # Load environment variables
    load_dotenv()
    api_key = os.getenv("BINANCE_TESTNET_API_KEY")
    api_secret = os.getenv("BINANCE_TESTNET_API_SECRET")

    if not api_key or not api_secret:
        print("❌ ERROR: Missing API credentials. Please check your .env file.")
        return

    # Initialize Client & Execute
    try:
        print_summary(args)
        
        client = BinanceFuturesClient(api_key=api_key, api_secret=api_secret)
        
        response = client.place_order(
            symbol=args.symbol,
            side=args.side,
            order_type=args.type,
            quantity=args.quantity,
            price=args.price
        )
        
        print_response(response)

    except Exception as e:
        print(f"\n❌ ORDER FAILED: {str(e)}")
        print("Check bot.log for detailed error trace.\n")

if __name__ == "__main__":
    main()