from ebayConnection import get_trading_api
from ebaysdk.exception import ConnectionError

api = get_trading_api()

request = {
    "Item": {
        "Title": "Sandbox Test Listing via AddItem",
        "Description": "This listing was created using the eBay Trading API AddItem call.",
        "PrimaryCategory": {
            "CategoryID": "111422"  # Sandbox-safe category
        },
        "StartPrice": "24.99",
        "CategoryMappingAllowed": True,
        "Country": "US",
        "Currency": "USD",
        "ConditionID": 1000,  # New
        "ListingDuration": "Days_7",
        "ListingType": "FixedPriceItem",
        "Quantity": 1,

        "PaymentMethods": "PayPal",
        "PayPalEmailAddress": "seller@example.com",

        "DispatchTimeMax": 3,
        "ShippingDetails": {
            "ShippingType": "Flat",
            "ShippingServiceOptions": {
                "ShippingServicePriority": 1,
                "ShippingService": "USPSFirstClass",
                "ShippingServiceCost": "5.00"
            }
        },

        "ReturnPolicy": {
            "ReturnsAcceptedOption": "ReturnsAccepted",
            "RefundOption": "MoneyBack",
            "ReturnsWithinOption": "Days_30",
            "ShippingCostPaidByOption": "Buyer"
        },

        "Site": "US"
    }
}

try:
    response = api.execute("AddItem", request)
    print("✅ Listing created successfully")
    print("Item ID:", response.reply.ItemID)

except ConnectionError as e:
    print("❌ AddItem failed")
    print(e)
