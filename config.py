def get_brand(campaign_name):
    if campaign_name.startswith("UP_"):
        return "Urban Platter"
    elif campaign_name.startswith("BA_"):
        return "Basic Ayurveda"
    elif campaign_name.startswith("AU_"):
        return "Aurvaedic"
    return "Unknown"
