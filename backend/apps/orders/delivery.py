
NIGERIAN_STATES = {
    "Abia": ["Umuahia", "Aba"],
    "Adamawa": ["Yola", "Mubi"],
    "Akwa Ibom": ["Uyo", "Eket", "Ikot Ekpene"],
    "Anambra": ["Awka", "Onitsha", "Nnewi"],
    "Bauchi": ["Bauchi", "Azare"],
    "Bayelsa": ["Yenagoa", "Brass"],
    "Benue": ["Makurdi", "Gboko"],
    "Borno": ["Maiduguri", "Biu"],
    "Cross River": ["Calabar", "Ikom"],
    "Delta": ["Asaba", "Warri", "Sapele"],
    "Ebonyi": ["Abakaliki"],
    "Edo": ["Benin City", "Auchi"],
    "Ekiti": ["Ado-Ekiti"],
    "Enugu": ["Enugu", "Nsukka"],
    "FCT": ["Abuja", "Gwagwalada", "Kubwa"],
    "Gombe": ["Gombe"],
    "Imo": ["Owerri", "Orlu"],
    "Jigawa": ["Dutse"],
    "Kaduna": ["Kaduna", "Zaria"],
    "Kano": ["Kano"],
    "Katsina": ["Katsina"],
    "Kebbi": ["Birnin Kebbi"],
    "Kogi": ["Lokoja", "Okene"],
    "Kwara": ["Ilorin"],
    "Lagos": [
        "Ikeja", "Lekki", "Victoria Island",
        "Surulere", "Yaba", "Ikorodu", "Badagry",
    ],
    "Nasarawa": ["Lafia", "Keffi"],
    "Niger": ["Minna", "Suleja"],
    "Ogun": ["Abeokuta", "Sagamu", "Ijebu-Ode"],
    "Ondo": ["Akure", "Ondo"],
    "Osun": ["Osogbo", "Ile-Ife"],
    "Oyo": ["Ibadan", "Ogbomosho"],
    "Plateau": ["Jos"],
    "Rivers": ["Port Harcourt", "Obio-Akpor", "Eleme"],
    "Sokoto": ["Sokoto"],
    "Taraba": ["Jalingo"],
    "Yobe": ["Damaturu"],
    "Zamfara": ["Gusau"],
}


PICKUP_LOCATIONS = [
    "LuxeLane Pickup Point - Lagos",
    "LuxeLane Pickup Point - Abuja",
    "LuxeLane Pickup Point - Port Harcourt",
]


def validate_delivery_address(state, city, street_address):
    if state not in NIGERIAN_STATES:
        raise ValueError("Please select a valid Nigerian state.")

    if not city or not city.strip():
        raise ValueError("Please enter your city.")

    if not street_address or not street_address.strip():
        raise ValueError("Please enter your street address.")

    return True


def get_delivery_fee(method, merchandise_subtotal):
    from django.conf import settings
    from decimal import Decimal

    subtotal = Decimal(str(merchandise_subtotal))

    if (
        method == "STANDARD"
        and subtotal >= Decimal(str(settings.FREE_DELIVERY_THRESHOLD))
    ):
        return Decimal("0.00")

    fees = {
        "STANDARD": settings.STANDARD_DELIVERY_FEE,
        "EXPRESS": settings.EXPRESS_DELIVERY_FEE,
        "PICKUP": settings.STORE_PICKUP_FEE,
    }

    if method not in fees:
        raise ValueError("Please select a valid delivery method.")

    return Decimal(str(fees[method])).quantize(Decimal("0.01"))
