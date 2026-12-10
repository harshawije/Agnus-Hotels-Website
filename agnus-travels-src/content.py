"""Website content for Agnus Travels.

Edit the text here to change what the site shows. Nothing in this file is
stored in the database, so changes need no migration.
"""

IMG = 'https://images.squarespace-cdn.com/content/v1/5cb1c074e6666973dc2dc962/'

PHOTOS = {
    'fort': IMG + '1556860104077-W3XQX6SJWLD4SROP368Y/Fort.jpg',
    'unawatuna': IMG + '1556860064946-LPODG3H44BP0WN2BYS77/Unawatuna.jpg',
    'jungle_beach': IMG + '1556860227999-V4VAVXB2LABKD8Z9SCMY/i-JsrhpPJ-X3.jpg',
    'pagoda': IMG + '1556860987086-V8B639ZXS93QDXCLUN3Q/_SHW1178.jpg',
    'whales': IMG + '1556860624916-DYJVEBQM27EDJAXFS9DU/46761022_10216241776729820_3789568190653136896_o.jpg',
    'stilt': IMG + '1556883460420-ZNKGRBDK2RS5LCAH0X0K/RRS_2397+3.jpg',
    'hotel': IMG + '1688526292125-UPKU0HVSZS0HEZT6C3SK/_SHW2710.jpg',
    'food': IMG + '1555162415356-FMIEIII1FMHNEFQIZ2PR/kottu_roti.jpg',
}

SERVICES = [
    {
        'icon': 'route',
        'title': 'Tailor-made tours',
        'text': 'Private itineraries built around your dates, pace and interests, from a long weekend on the coast to two weeks around the island.',
        'points': ['Private air-conditioned vehicle', 'Hand-picked hotels in every budget', 'Day-by-day plan before you pay'],
    },
    {
        'icon': 'car',
        'title': 'Airport transfers & chauffeur drives',
        'text': 'Meet-and-greet at Bandaranaike International Airport (CMB) and transfers anywhere on the island, with English-speaking chauffeurs.',
        'points': ['Flight tracking on arrival', 'Cars, vans and coaches', 'Fixed quote, agreed in advance'],
    },
    {
        'icon': 'bed',
        'title': 'Hotel reservations',
        'text': 'From boutique hillside hotels to beach villas and tea-country bungalows, booked and confirmed in writing.',
        'points': ['Boutique and family-run stays', 'Room-type advice', 'Written confirmation for every night'],
    },
    {
        'icon': 'compass',
        'title': 'Day excursions',
        'text': 'Galle Fort walks, whale watching from Mirissa, safaris in Yala and Udawalawe, and quiet beaches most visitors miss.',
        'points': ['Licensed local guides', 'Operator schedules checked for you', 'Pick-up from your hotel'],
    },
    {
        'icon': 'users',
        'title': 'Groups, weddings & corporate',
        'text': 'Transport, rooms and programmes for families, wedding parties, retreats and company trips.',
        'points': ['One coordinator for the group', 'Rooming lists and schedules', 'Consolidated invoicing'],
    },
    {
        'icon': 'shield',
        'title': 'On-trip support',
        'text': 'One point of contact from your first message to your departure, reachable on phone and WhatsApp while you travel.',
        'points': ['Changes handled for you', 'Local knowledge on the ground', 'Clear documents and vouchers'],
    },
]

JOURNEYS = [
    {
        'slug': 'galle-and-the-southern-coast',
        'title': 'Galle & the Southern Coast',
        'region': 'South coast',
        'duration': '5 days · 4 nights',
        'photo': 'fort',
        'alt': 'The ramparts and lighthouse of Galle Fort above the sea',
        'summary': 'Colonial ramparts, quiet bays and sunset from the Rumassala hillside, all within an hour of Galle.',
        'highlights': ['Walking tour of Galle Fort, a UNESCO World Heritage Site', 'Jungle Beach and the Japanese Peace Pagoda', 'Stilt fishermen and a turtle hatchery near Koggala', 'Sunset over Galle Bay'],
        'days': [
            ('Arrive and transfer south', 'Meet your chauffeur at the airport and take the Southern Expressway to Unawatuna. The afternoon is yours.'),
            ('Galle Fort', 'A guided morning inside the 17th-century fort: the ramparts, lighthouse, churches and Dutch-era streets. Free afternoon for cafés and galleries.'),
            ('Rumassala', 'Walk the hillside to the Japanese Peace Pagoda, then swim at Jungle Beach. Evening drinks with a view of Galle Bay.'),
            ('Coastal culture', 'Stilt fishermen at Koggala, a visit to a turtle conservation project, and an optional boat trip on Koggala Lake.'),
            ('Departure', 'Breakfast, then a private transfer back to the airport or onward to your next stop.'),
        ],
        'includes': ['Private car and chauffeur throughout', 'Airport transfers', 'Guided Galle Fort walk', 'Accommodation with breakfast'],
    },
    {
        'slug': 'whales-and-wildlife',
        'title': 'Whales & Wildlife of the South',
        'region': 'South coast & Yala',
        'duration': '6 days · 5 nights',
        'photo': 'whales',
        'alt': 'Whales swimming in deep blue water off the south coast, seen from above',
        'summary': 'Blue whale season off Mirissa, leopards and elephants in Yala, and a slow coastal drive in between.',
        'highlights': ['Morning whale-watching trip from Mirissa (seasonal)', 'Two game drives in Yala National Park', 'Elephants at Udawalawe', 'Beach days on the south coast'],
        'days': [
            ('Arrive', 'Airport meet-and-greet and transfer to the south coast.'),
            ('Whale watching', 'An early boat from Mirissa with a selected operator. Blue whale sightings are most likely between November and April.'),
            ('To Yala', 'Drive east along the coast to Tissamaharama. Afternoon game drive in Yala.'),
            ('Yala', 'A full morning in the park looking for leopard, sloth bear, elephant and birdlife.'),
            ('Udawalawe', 'Afternoon safari in Udawalawe, known for its large herds of elephants, then return to the coast.'),
            ('Departure', 'Transfer to the airport.'),
        ],
        'includes': ['Private vehicle and chauffeur', 'Park jeeps and entrance tickets', 'Whale-watching boat tickets', 'Accommodation with breakfast'],
    },
    {
        'slug': 'beaches-and-bays',
        'title': 'Beaches & Bays',
        'region': 'Unawatuna to Tangalle',
        'duration': '7 days · 6 nights',
        'photo': 'jungle_beach',
        'alt': 'Jungle Beach, a small sheltered cove below the Rumassala hillside',
        'summary': 'An unhurried week of swimming, snorkelling and seafood along the south coast.',
        'highlights': ['Snorkelling at Unawatuna and Jungle Beach', 'Surf lessons in Weligama', 'Secluded coves near Tangalle', 'Fresh seafood dinners on the sand'],
        'days': [
            ('Arrive', 'Transfer to Unawatuna.'),
            ('Unawatuna', 'Beach day, with snorkelling gear and recommendations for the reef.'),
            ('Jungle Beach', 'Walk over Rumassala to Jungle Beach and the Peace Pagoda.'),
            ('Weligama', 'A beginner surf lesson in the gentle Weligama bay.'),
            ('Tangalle', 'Move to a beach stay further east, where the bays are wider and quieter.'),
            ('Free day', 'Rest, or add a half-day trip to Mulkirigala rock temple.'),
            ('Departure', 'Transfer to the airport.'),
        ],
        'includes': ['Private transfers between stays', 'Airport transfers', 'Accommodation with breakfast', 'Activity bookings on request'],
    },
    {
        'slug': 'classic-sri-lanka',
        'title': 'Classic Sri Lanka',
        'region': 'Island circuit',
        'duration': '10 days · 9 nights',
        'photo': 'pagoda',
        'alt': 'The white Japanese Peace Pagoda on the Rumassala hillside',
        'summary': 'Ancient cities, tea country and the south coast in one well-paced loop around the island.',
        'highlights': ['Sigiriya Rock Fortress and Dambulla cave temples', 'Kandy and the Temple of the Tooth', 'Tea country and the train to Ella', 'Galle Fort and the south coast'],
        'days': [
            ('Arrive', 'Transfer to the Cultural Triangle.'),
            ('Sigiriya', 'Climb Sigiriya Rock Fortress early, before the heat.'),
            ('Polonnaruwa', 'Cycle among the ruins of the medieval capital.'),
            ('Dambulla to Kandy', 'Dambulla cave temples, a spice garden, then Kandy.'),
            ('Kandy', 'The Temple of the Tooth and the Royal Botanic Gardens at Peradeniya.'),
            ('Tea country', 'Drive into the hills to Nuwara Eliya and visit a working tea factory.'),
            ('Train to Ella', 'One of the most scenic train rides in Asia, through tea estates to Ella.'),
            ('To the coast', 'Descend to the south coast via Ravana Falls.'),
            ('Galle', 'A guided walk around Galle Fort and a last evening by the sea.'),
            ('Departure', 'Transfer to the airport.'),
        ],
        'includes': ['Private vehicle and chauffeur for the whole tour', 'Train tickets (reserved seats, subject to availability)', 'Accommodation with breakfast', 'Entrance tickets listed in the plan'],
    },
]

STEPS = [
    ('Tell us about your trip', 'Send your dates, the number of travellers and what you would like to see. A rough idea is enough.'),
    ('Receive your proposal', 'We reply with a day-by-day plan, hotel options and a clear quote in writing.'),
    ('Refine and confirm', 'Adjust anything you like. Once you are happy, we confirm every booking and send your documents.'),
    ('Travel with support', 'Your chauffeur meets you on arrival, and our team is a phone call or WhatsApp message away throughout.'),
]

FAQS = [
    ('Do you only plan private tours?', 'Yes. Every itinerary is private and built for your party, so dates, hotels and pace can all be changed.'),
    ('How much does a tour cost?', 'It depends on dates, hotels and group size, so we quote each trip individually. The quote lists exactly what is and is not included.'),
    ('When is the best time to visit?', 'The south and west coasts are driest from November to April, and the east coast from May to September. We plan around the season for your dates.'),
    ('Can you arrange only an airport transfer or a single day trip?', 'Yes. Transfers, single excursions and hotel bookings can be arranged on their own.'),
    ('Do I need a visa for Sri Lanka?', 'Most visitors need an Electronic Travel Authorisation (ETA) before arrival. Check the official Sri Lanka Department of Immigration and Emigration website for current rules for your passport.'),
]


def get_journey(slug):
    for journey in JOURNEYS:
        if journey['slug'] == slug:
            return journey
    return None
