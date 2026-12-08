"""Shared educational content for the World exploration modules.

The data in this module is the single source for the five new World modules.
It is exposed to the browser as JSON through ``core.views.world`` while every
visible sentence is translated through the existing gettext catalogs.
"""
from django.utils.translation import gettext


COMPARISON_BODIES = [
    {
        "id": "sun", "nameKey": "planetSun", "typeKey": "tierStar",
        "color": "#ffb347", "texture": "sun.jpg",
        "diameterKm": 1392700, "massKg": 1.989e30, "gravity": 274,
        "temperatureC": 5500, "rotationHours": 609.12, "orbitalDays": None,
        "moons": 8, "size": 2.6,
    },
    {
        "id": "mercury", "nameKey": "planetMercury", "typeKey": "tierRocky",
        "color": "#a9a49b", "texture": "mercury.jpg",
        "diameterKm": 4879, "massKg": 3.301e23, "gravity": 3.7,
        "temperatureC": 167, "rotationHours": 1407.6, "orbitalDays": 88,
        "moons": 0, "size": 0.34,
        "distanceKm": 57.9, "distanceUnitKey": "millionKm", "au": 0.39,
        "visual": {
            "bumpScale": 0.025, "roughness": 0.86,
            "atmosphereColor": None, "atmosphereIntensity": 0,
            "coreColor": "#3a3733", "clouds": False, "rings": False,
        },
    },
    {
        "id": "venus", "nameKey": "planetVenus", "typeKey": "tierRocky",
        "color": "#e8c98a", "texture": "venus.jpg",
        "diameterKm": 12104, "massKg": 4.867e24, "gravity": 8.87,
        "temperatureC": 464, "rotationHours": -5832.5, "orbitalDays": 224.7,
        "moons": 0, "size": 0.58,
        "distanceKm": 108.2, "distanceUnitKey": "millionKm", "au": 0.72,
        "visual": {
            "bumpScale": 0.025, "roughness": 0.86,
            "atmosphereColor": "#f6d89a", "atmosphereIntensity": 1.05,
            "coreColor": "#8b6428", "clouds": False, "rings": False,
        },
    },
    {
        "id": "earth", "nameKey": "planetEarth", "typeKey": "tierRocky",
        "color": "#4f9bd8", "texture": "earth_daymap.jpg",
        "diameterKm": 12742, "massKg": 5.972e24, "gravity": 9.81,
        "temperatureC": 15, "rotationHours": 23.93, "orbitalDays": 365.25,
        "moons": 1, "size": 0.62,
        "distanceKm": 149.6, "distanceUnitKey": "millionKm", "au": 1,
        "visual": {
            "bumpScale": 0.025, "roughness": 0.62,
            "atmosphereColor": "#5da9ff", "atmosphereIntensity": 1.15,
            "coreColor": "#c8ad6d", "clouds": True, "rings": False,
        },
    },
    {
        "id": "mars", "nameKey": "planetMars", "typeKey": "tierRocky",
        "color": "#c4643c", "texture": "mars.jpg",
        "diameterKm": 6779, "massKg": 6.417e23, "gravity": 3.71,
        "temperatureC": -63, "rotationHours": 24.62, "orbitalDays": 687,
        "moons": 2, "size": 0.44,
        "distanceKm": 227.9, "distanceUnitKey": "millionKm", "au": 1.52,
        "visual": {
            "bumpScale": 0.025, "roughness": 0.86,
            "atmosphereColor": "#e08a5a", "atmosphereIntensity": 0.45,
            "coreColor": "#5b2518", "clouds": False, "rings": False,
        },
    },
    {
        "id": "jupiter", "nameKey": "planetJupiter", "typeKey": "tierGas",
        "color": "#d9b894", "texture": "jupiter.jpg",
        "diameterKm": 139820, "massKg": 1.898e27, "gravity": 24.79,
        "temperatureC": -110, "rotationHours": 9.93, "orbitalDays": 4332.6,
        "moons": 95, "size": 1.55,
        "distanceKm": 778.5, "distanceUnitKey": "millionKm", "au": 5.2,
        "visual": {
            "bumpScale": 0.008, "roughness": 0.86,
            "atmosphereColor": "#f1d4b4", "atmosphereIntensity": 0.4,
            "coreColor": "#75513d", "clouds": False, "rings": False,
        },
    },
    {
        "id": "saturn", "nameKey": "planetSaturn", "typeKey": "tierGas",
        "color": "#e3c98f", "texture": "saturn.jpg",
        "diameterKm": 116460, "massKg": 5.683e26, "gravity": 10.44,
        "temperatureC": -140, "rotationHours": 10.66, "orbitalDays": 10759,
        "moons": 146, "size": 1.32,
        "distanceKm": 1.43, "distanceUnitKey": "billionKm", "au": 9.58,
        "visual": {
            "bumpScale": 0.008, "roughness": 0.86,
            "atmosphereColor": "#f3dfb5", "atmosphereIntensity": 0.42,
            "coreColor": "#84683e", "clouds": False, "rings": True,
        },
    },
    {
        "id": "uranus", "nameKey": "planetUranus", "typeKey": "tierIce",
        "color": "#8ce0e5", "texture": "uranus.jpg",
        "diameterKm": 50724, "massKg": 8.681e25, "gravity": 8.69,
        "temperatureC": -195, "rotationHours": -17.24, "orbitalDays": 30688.5,
        "moons": 28, "size": 0.98,
        "distanceKm": 2.87, "distanceUnitKey": "billionKm", "au": 19.2,
        "visual": {
            "bumpScale": 0.025, "roughness": 0.86,
            "atmosphereColor": "#9beaf2", "atmosphereIntensity": 0.7,
            "coreColor": "#4a9aa8", "clouds": False, "rings": False,
        },
    },
    {
        "id": "neptune", "nameKey": "planetNeptune", "typeKey": "tierIce",
        "color": "#4f70d8", "texture": "neptune.jpg",
        "diameterKm": 49244, "massKg": 1.024e26, "gravity": 11.15,
        "temperatureC": -200, "rotationHours": 16.11, "orbitalDays": 60195,
        "moons": 16, "size": 0.95,
        "distanceKm": 4.5, "distanceUnitKey": "billionKm", "au": 30.1,
        "visual": {
            "bumpScale": 0.025, "roughness": 0.86,
            "atmosphereColor": "#5f89ff", "atmosphereIntensity": 0.8,
            "coreColor": "#10277e", "clouds": False, "rings": False,
        },
    },
]

MISSION_FILTERS = [
    {"id": "all", "labelKey": "missionsAllTargets"},
    {"id": "sun", "labelKey": "planetSun"},
    {"id": "mercury", "labelKey": "planetMercury"},
    {"id": "mars", "labelKey": "planetMars"},
    {"id": "jupiter", "labelKey": "planetJupiter"},
    {"id": "saturn", "labelKey": "planetSaturn"},
    {"id": "moon", "labelKey": "missionFilterMoon"},
    {"id": "deep", "labelKey": "missionFilterDeepSpace"},
]

MISSIONS = [
    {
        "id": "voyager1", "name": "Voyager 1", "agency": "NASA",
        "launchDate": "1977-09-05", "statusKey": "missionStatusExtended",
        "target": "Interstellar space", "filter": "deep", "focus": None,
        "visual": "probe",
        "historyKey": "missionVoyager1History",
        "goalKey": "missionVoyager1Goal", "discoveryKey": "missionVoyager1Discovery",
        "source": "https://science.nasa.gov/mission/voyager/",
    },
    {
        "id": "voyager2", "name": "Voyager 2", "agency": "NASA",
        "launchDate": "1977-08-20", "statusKey": "missionStatusExtended",
        "target": "Outer planets · interstellar space", "filter": "deep", "focus": None,
        "visual": "probe",
        "historyKey": "missionVoyager2History",
        "goalKey": "missionVoyager2Goal", "discoveryKey": "missionVoyager2Discovery",
        "source": "https://science.nasa.gov/mission/voyager/",
    },
    {
        "id": "apollo11", "name": "Apollo 11", "agency": "NASA",
        "launchDate": "1969-07-16", "statusKey": "missionStatusCompleted",
        "target": "Earth's Moon", "filter": "moon", "focus": None,
        "visual": "lander",
        "historyKey": "missionApollo11History",
        "goalKey": "missionApollo11Goal", "discoveryKey": "missionApollo11Discovery",
        "source": "https://www.nasa.gov/mission/apollo-11/",
    },
    {
        "id": "parker", "name": "Parker Solar Probe", "agency": "NASA",
        "launchDate": "2018-08-12", "statusKey": "missionStatusActive",
        "target": "The Sun", "filter": "sun", "focus": "sun",
        "visual": "probe",
        "historyKey": "missionParkerHistory",
        "goalKey": "missionParkerGoal", "discoveryKey": "missionParkerDiscovery",
        "source": "https://science.nasa.gov/mission/parker-solar-probe/",
    },
    {
        "id": "solar-orbiter", "name": "Solar Orbiter", "agency": "ESA · NASA",
        "launchDate": "2020-02-10", "statusKey": "missionStatusActive",
        "target": "The Sun · polar regions", "filter": "sun", "focus": "sun",
        "visual": "probe",
        "historyKey": "missionSolarOrbiterHistory",
        "goalKey": "missionSolarOrbiterGoal", "discoveryKey": "missionSolarOrbiterDiscovery",
        "source": "https://science.nasa.gov/mission/solar-orbiter/",
    },
    {
        "id": "webb", "name": "James Webb Space Telescope", "agency": "NASA · ESA · CSA",
        "launchDate": "2021-12-25", "statusKey": "missionStatusActive",
        "target": "Early universe · exoplanets", "filter": "deep", "focus": None,
        "visual": "telescope",
        "historyKey": "missionWebbHistory",
        "goalKey": "missionWebbGoal", "discoveryKey": "missionWebbDiscovery",
        "source": "https://science.nasa.gov/mission/webb/",
    },
    {
        "id": "hubble", "name": "Hubble Space Telescope", "agency": "NASA · ESA",
        "launchDate": "1990-04-24", "statusKey": "missionStatusActive",
        "target": "Earth orbit · deep universe", "filter": "deep", "focus": None,
        "visual": "telescope",
        "historyKey": "missionHubbleHistory",
        "goalKey": "missionHubbleGoal", "discoveryKey": "missionHubbleDiscovery",
        "source": "https://science.nasa.gov/mission/hubble/",
    },
    {
        "id": "perseverance", "name": "Perseverance", "agency": "NASA",
        "launchDate": "2020-07-30", "statusKey": "missionStatusActive",
        "target": "Mars · Jezero Crater", "filter": "mars", "focus": "mars",
        "visual": "rover",
        "historyKey": "missionPerseveranceHistory",
        "goalKey": "missionPerseveranceGoal", "discoveryKey": "missionPerseveranceDiscovery",
        "source": "https://science.nasa.gov/mission/mars-2020-perseverance/",
    },
    {
        "id": "curiosity", "name": "Curiosity", "agency": "NASA",
        "launchDate": "2011-11-26", "statusKey": "missionStatusActive",
        "target": "Mars · Gale Crater", "filter": "mars", "focus": "mars",
        "visual": "rover",
        "historyKey": "missionCuriosityHistory",
        "goalKey": "missionCuriosityGoal", "discoveryKey": "missionCuriosityDiscovery",
        "source": "https://science.nasa.gov/mission/msl-curiosity/",
    },
    {
        "id": "cassini", "name": "Cassini–Huygens", "agency": "NASA · ESA · ASI",
        "launchDate": "1997-10-15", "statusKey": "missionStatusCompleted",
        "target": "Saturn · Titan", "filter": "saturn", "focus": "saturn",
        "visual": "orbiter",
        "historyKey": "missionCassiniHistory",
        "goalKey": "missionCassiniGoal", "discoveryKey": "missionCassiniDiscovery",
        "source": "https://science.nasa.gov/mission/cassini/",
    },
    {
        "id": "new-horizons", "name": "New Horizons", "agency": "NASA",
        "launchDate": "2006-01-19", "statusKey": "missionStatusExtended",
        "target": "Pluto · Kuiper Belt", "filter": "deep", "focus": None,
        "visual": "flyby",
        "historyKey": "missionNewHorizonsHistory",
        "goalKey": "missionNewHorizonsGoal", "discoveryKey": "missionNewHorizonsDiscovery",
        "source": "https://science.nasa.gov/mission/new-horizons/",
    },
    {
        "id": "juno", "name": "Juno", "agency": "NASA",
        "launchDate": "2011-08-05", "statusKey": "missionStatusActive",
        "target": "Jupiter", "filter": "jupiter", "focus": "jupiter",
        "visual": "orbiter",
        "historyKey": "missionJunoHistory",
        "goalKey": "missionJunoGoal", "discoveryKey": "missionJunoDiscovery",
        "source": "https://science.nasa.gov/mission/juno/",
    },
    {
        "id": "messenger", "name": "MESSENGER", "agency": "NASA",
        "launchDate": "2004-08-03", "statusKey": "missionStatusCompleted",
        "target": "Mercury", "filter": "mercury", "focus": "mercury",
        "visual": "orbiter",
        "historyKey": "missionMessengerHistory",
        "goalKey": "missionMessengerGoal", "discoveryKey": "missionMessengerDiscovery",
        "source": "https://science.nasa.gov/mission/messenger/",
    },
]

TOUR_STOPS = [
    {"id": "sun", "nameKey": "planetSun", "descKey": "sunDescription", "factKey": "sunFact", "focus": "sun"},
    {"id": "mercury", "nameKey": "planetMercury", "descKey": "planetMercuryDescription", "factKey": "factMercuryHighlight", "focus": "mercury"},
    {"id": "venus", "nameKey": "planetVenus", "descKey": "planetVenusDescription", "factKey": "factVenusHighlight", "focus": "venus"},
    {"id": "earth", "nameKey": "planetEarth", "descKey": "planetEarthDescription", "factKey": "factEarthHighlight", "focus": "earth"},
    {"id": "mars", "nameKey": "planetMars", "descKey": "planetMarsDescription", "factKey": "factMarsHighlight", "focus": "mars"},
    {"id": "jupiter", "nameKey": "planetJupiter", "descKey": "planetJupiterDescription", "factKey": "factJupiterHighlight", "focus": "jupiter"},
    {"id": "saturn", "nameKey": "planetSaturn", "descKey": "planetSaturnDescription", "factKey": "factSaturnHighlight", "focus": "saturn"},
    {"id": "uranus", "nameKey": "planetUranus", "descKey": "planetUranusDescription", "factKey": "factUranusHighlight", "focus": "uranus"},
    {"id": "neptune", "nameKey": "planetNeptune", "descKey": "planetNeptuneDescription", "factKey": "factNeptuneHighlight", "focus": "neptune"},
]

EXPLORER_LAYERS = [
    {"id": "atmosphere", "labelKey": "explorerAtmosphere", "descKey": "explorerAtmosphereDesc", "color": "#79c8ff"},
    {"id": "surface", "labelKey": "explorerSurface", "descKey": "explorerSurfaceDesc", "color": "#c9a678"},
    {"id": "core", "labelKey": "explorerCore", "descKey": "explorerCoreDesc", "color": "#ffad57"},
]

EARTH_LAYERS = [
    {
        "id": "earthInnerCore", "labelKey": "explorerEarthInnerCore",
        "descKey": "explorerEarthInnerCoreDesc", "color": "#F2D36A",
        "radius": 0.30, "innerRadius": 0, "outerRadius": 0.30,
        "style": "solidCore", "approximate": False,
    },
    {
        "id": "earthOuterCore", "labelKey": "explorerEarthOuterCore",
        "descKey": "explorerEarthOuterCoreDesc", "color": "#D8741F",
        "radius": 0.85, "innerRadius": 0.30, "outerRadius": 0.85,
        "style": "liquidCore", "approximate": False,
    },
    {
        "id": "earthMantle", "labelKey": "explorerEarthMantle",
        "descKey": "explorerEarthMantleDesc", "color": "#8C3A28",
        "radius": 1.50, "innerRadius": 0.85, "outerRadius": 1.50,
        "style": "mantle", "approximate": False,
    },
    {
        "id": "earthCrust", "labelKey": "explorerEarthCrust",
        "descKey": "explorerEarthCrustDesc", "color": "#76675B",
        "radius": 1.56, "innerRadius": 1.50, "outerRadius": 1.56,
        "style": "crust", "approximate": False,
    },
]


def _interior_layer(layer_id, label_key, desc_key, color, inner, outer, style, approximate=False):
    """Build one concentric Explorer layer entry.

    Radii are scene units; the outermost scene radius is 1.56. Interior
    proportions follow published planetary models, with thin surface layers
    slightly exaggerated so they remain readable in the 3D cutaway.
    """
    return {
        "id": layer_id, "labelKey": label_key, "descKey": desc_key,
        "color": color, "radius": outer, "innerRadius": inner,
        "outerRadius": outer, "style": style, "approximate": approximate,
    }


PLANET_LAYERS = {
    "mercury": [
        _interior_layer(
            "mercuryIronCore", "explorerSolidIronCore", "explorerMercuryCoreDesc",
            "#E8D8A0", 0, 0.66, "solidCore", True,
        ),
        _interior_layer(
            "mercuryLiquidCore", "explorerLiquidIronCore", "explorerMercuryOuterCoreDesc",
            "#C8783F", 0.66, 1.33, "liquidCore",
        ),
        _interior_layer(
            "mercuryMantle", "explorerSilicateMantle", "explorerMercuryMantleDesc",
            "#9E8E77", 1.33, 1.54, "mantle",
        ),
        _interior_layer(
            "mercuryCrust", "explorerRockyCrust", "explorerMercuryCrustDesc",
            "#6E6A63", 1.54, 1.56, "crust",
        ),
    ],
    "venus": [
        _interior_layer(
            "venusCore", "explorerLiquidIronCore", "explorerVenusCoreDesc",
            "#F0A84F", 0, 0.86, "liquidCore", True,
        ),
        _interior_layer(
            "venusMantle", "explorerSilicateMantle", "explorerVenusMantleDesc",
            "#C25A3C", 0.86, 1.50, "mantle",
        ),
        _interior_layer(
            "venusCrust", "explorerBasalticCrust", "explorerVenusCrustDesc",
            "#B98A55", 1.50, 1.56, "crust",
        ),
    ],
    "earth": EARTH_LAYERS,
    "mars": [
        _interior_layer(
            "marsCore", "explorerIronSulfideCore", "explorerMarsCoreDesc",
            "#E2763C", 0, 0.84, "liquidCore", True,
        ),
        _interior_layer(
            "marsMantle", "explorerSilicateMantle", "explorerMarsMantleDesc",
            "#B04A32", 0.84, 1.50, "mantle",
        ),
        _interior_layer(
            "marsCrust", "explorerBasalticCrust", "explorerMarsCrustDesc",
            "#D98B5A", 1.50, 1.56, "crust",
        ),
    ],
    "jupiter": [
        _interior_layer(
            "jupiterCore", "explorerDilutedCore", "explorerJupiterCoreDesc",
            "#C9A227", 0, 0.31, "solidCore", True,
        ),
        _interior_layer(
            "jupiterMetallic", "explorerMetallicHydrogen", "explorerJupiterMetallicDesc",
            "#F2C14E", 0.31, 1.22, "liquidCore",
        ),
        _interior_layer(
            "jupiterMolecular", "explorerMolecularHydrogen", "explorerJupiterMolecularDesc",
            "#D98C5F", 1.22, 1.51, "gas",
        ),
        _interior_layer(
            "jupiterClouds", "explorerCloudLayers", "explorerJupiterCloudsDesc",
            "#E8D9B5", 1.51, 1.56, "clouds",
        ),
    ],
    "saturn": [
        _interior_layer(
            "saturnCore", "explorerDilutedCore", "explorerSaturnCoreDesc",
            "#D6B25C", 0, 0.36, "solidCore", True,
        ),
        _interior_layer(
            "saturnMetallic", "explorerMetallicHydrogen", "explorerSaturnMetallicDesc",
            "#F3D37A", 0.36, 1.04, "liquidCore",
        ),
        _interior_layer(
            "saturnMolecular", "explorerMolecularHydrogen", "explorerSaturnMolecularDesc",
            "#CFA46C", 1.04, 1.50, "gas",
        ),
        _interior_layer(
            "saturnClouds", "explorerCloudLayers", "explorerSaturnCloudsDesc",
            "#EFE1B8", 1.50, 1.56, "clouds",
        ),
    ],
    "uranus": [
        _interior_layer(
            "uranusCore", "explorerRockyCore", "explorerUranusCoreDesc",
            "#7E8A8F", 0, 0.52, "solidCore", True,
        ),
        _interior_layer(
            "uranusMantle", "explorerIonicWaterMantle", "explorerUranusMantleDesc",
            "#4FC3C7", 0.52, 1.34, "ionicMantle", True,
        ),
        _interior_layer(
            "uranusEnvelope", "explorerGasEnvelope", "explorerUranusEnvelopeDesc",
            "#9FE3E6", 1.34, 1.51, "gas",
        ),
        _interior_layer(
            "uranusAtmosphere", "explorerAtmosphere", "explorerUranusAtmosphereDesc",
            "#C7F2F2", 1.51, 1.56, "clouds",
        ),
    ],
    "neptune": [
        _interior_layer(
            "neptuneCore", "explorerRockyCore", "explorerNeptuneCoreDesc",
            "#3F5AA6", 0, 0.60, "solidCore", True,
        ),
        _interior_layer(
            "neptuneMantle", "explorerIonicWaterMantle", "explorerNeptuneMantleDesc",
            "#2F8FD0", 0.60, 1.36, "ionicMantle", True,
        ),
        _interior_layer(
            "neptuneEnvelope", "explorerGasEnvelope", "explorerNeptuneEnvelopeDesc",
            "#6FA8F5", 1.36, 1.51, "gas",
        ),
        _interior_layer(
            "neptuneAtmosphere", "explorerAtmosphere", "explorerNeptuneAtmosphereDesc",
            "#A9C8FF", 1.51, 1.56, "clouds",
        ),
    ],
}

# --- Shared identifiers used by server-side validation ---------------------
PLANET_IDS = [body["id"] for body in COMPARISON_BODIES if body["id"] != "sun"]
BODY_IDS = [body["id"] for body in COMPARISON_BODIES]
MISSION_IDS = [mission["id"] for mission in MISSIONS]
TOUR_IDS = [stop["id"] for stop in TOUR_STOPS]

# --- Deep-space knowledge --------------------------------------------------
GALAXY_CATEGORIES = [
    {"id": "galaxy", "labelKey": "galaxyCategoryGalaxy"},
    {"id": "star", "labelKey": "galaxyCategoryStar"},
    {"id": "nebula", "labelKey": "galaxyCategoryNebula"},
    {"id": "exoplanet", "labelKey": "galaxyCategoryExoplanet"},
    {"id": "black-hole", "labelKey": "galaxyCategoryBlackHole"},
    {"id": "deep-space", "labelKey": "galaxyCategoryDeepSpace"},
]

# Distances are light-years from Earth. A logarithmic layout is applied by the
# browser so Solar System and extragalactic scales can share one readable map.
GALAXY_OBJECTS = [
    {
        "id": "milky-way", "name": "Milky Way", "category": "galaxy",
        "distanceLy": 0, "angle": 0, "visual": "galaxy",
        "summaryKey": "galaxyMilkyWaySummary",
        "source": "https://science.nasa.gov/milky-way-galaxy/",
    },
    {
        "id": "andromeda", "name": "Andromeda Galaxy", "category": "galaxy",
        "distanceLy": 2537000, "angle": 42, "visual": "galaxy",
        "summaryKey": "galaxyAndromedaSummary",
        "source": "https://science.nasa.gov/universe/galaxies/andromeda/",
    },
    {
        "id": "sirius", "name": "Sirius", "category": "star",
        "distanceLy": 8.6, "angle": 128, "visual": "star",
        "summaryKey": "galaxySiriusSummary",
        "source": "https://science.nasa.gov/skywatching/whats-up/stars/",
    },
    {
        "id": "vega", "name": "Vega", "category": "star",
        "distanceLy": 25, "angle": 205, "visual": "star",
        "summaryKey": "galaxyVegaSummary",
        "source": "https://science.nasa.gov/skywatching/whats-up/stars/",
    },
    {
        "id": "betelgeuse", "name": "Betelgeuse", "category": "star",
        "distanceLy": 548, "angle": 287, "visual": "star",
        "summaryKey": "galaxyBetelgeuseSummary",
        "source": "https://science.nasa.gov/universe/stars/variables/betelgeuse/",
    },
    {
        "id": "orion-nebula", "name": "Orion Nebula", "category": "nebula",
        "distanceLy": 1344, "angle": 18, "visual": "nebula",
        "summaryKey": "galaxyOrionSummary",
        "source": "https://science.nasa.gov/mission/webb/orion-nebula/",
    },
    {
        "id": "crab-nebula", "name": "Crab Nebula", "category": "nebula",
        "distanceLy": 6500, "angle": 96, "visual": "nebula",
        "summaryKey": "galaxyCrabSummary",
        "source": "https://science.nasa.gov/universe/nebulae/crab-nebula/",
    },
    {
        "id": "proxima-b", "name": "Proxima Centauri b", "category": "exoplanet",
        "distanceLy": 4.24, "angle": 244, "visual": "exoplanet",
        "summaryKey": "galaxyProximaSummary",
        "source": "https://science.nasa.gov/exoplanet-catalog/proxima-centauri-b/",
    },
    {
        "id": "trappist-1", "name": "TRAPPIST-1 system", "category": "exoplanet",
        "distanceLy": 40.7, "angle": 158, "visual": "exoplanet",
        "summaryKey": "galaxyTrappistSummary",
        "source": "https://science.nasa.gov/mission/webb/trappist-1/",
    },
    {
        "id": "kepler-186f", "name": "Kepler-186f", "category": "exoplanet",
        "distanceLy": 582, "angle": 332, "visual": "exoplanet",
        "summaryKey": "galaxyKeplerSummary",
        "source": "https://science.nasa.gov/exoplanet-catalog/kepler-186f/",
    },
    {
        "id": "sagittarius-a", "name": "Sagittarius A*", "category": "black-hole",
        "distanceLy": 26000, "angle": 68, "visual": "blackhole",
        "summaryKey": "galaxySagittariusSummary",
        "source": "https://science.nasa.gov/universe/black-holes/sagittarius-a/",
    },
    {
        "id": "cygnus-x1", "name": "Cygnus X-1", "category": "black-hole",
        "distanceLy": 7200, "angle": 220, "visual": "blackhole",
        "summaryKey": "galaxyCygnusSummary",
        "source": "https://science.nasa.gov/universe/black-holes/cygnus-x-1/",
    },
    {
        "id": "sombrero", "name": "Sombrero Galaxy", "category": "deep-space",
        "distanceLy": 31000000, "angle": 12, "visual": "galaxy",
        "summaryKey": "galaxySombreroSummary",
        "source": "https://science.nasa.gov/universe/galaxies/sombrero/",
    },
]
GALAXY_IDS = [obj["id"] for obj in GALAXY_OBJECTS]

# --- Encyclopedia ----------------------------------------------------------
ENCYCLOPEDIA_CATEGORIES = [
    {"id": "solar-system", "labelKey": "encyclopediaSolarSystem"},
    {"id": "stars", "labelKey": "encyclopediaStars"},
    {"id": "galaxies", "labelKey": "encyclopediaGalaxies"},
    {"id": "black-holes", "labelKey": "encyclopediaBlackHoles"},
    {"id": "nebulae", "labelKey": "encyclopediaNebulae"},
    {"id": "moons", "labelKey": "encyclopediaMoons"},
    {"id": "asteroids", "labelKey": "encyclopediaAsteroids"},
    {"id": "comets", "labelKey": "encyclopediaComets"},
    {"id": "exoplanets", "labelKey": "encyclopediaExoplanets"},
    {"id": "space-exploration", "labelKey": "encyclopediaSpaceExploration"},
]

ENCYCLOPEDIA_ARTICLES = [
    {
        "id": "sun", "category": "solar-system", "titleKey": "articleSunTitle",
        "summaryKey": "articleSunSummary", "factKey": "sunFact", "visual": "star",
        "related": ["solar-system", "mercury", "earth"],
        "source": "https://science.nasa.gov/sun/",
    },
    {
        "id": "solar-system", "category": "solar-system", "titleKey": "articleSolarSystemTitle",
        "summaryKey": "articleSolarSystemSummary", "factKey": "articleSolarSystemFact", "visual": "orbit",
        "related": ["sun", "earth", "asteroids"],
        "source": "https://science.nasa.gov/solar-system/",
    },
    {
        "id": "sirius", "category": "stars", "titleKey": "articleSiriusTitle",
        "summaryKey": "articleSiriusSummary", "factKey": "articleSiriusFact", "visual": "star",
        "related": ["life-of-stars", "vega"],
        "source": "https://science.nasa.gov/universe/stars/",
    },
    {
        "id": "life-of-stars", "category": "stars", "titleKey": "articleStarLifeTitle",
        "summaryKey": "articleStarLifeSummary", "factKey": "articleStarLifeFact", "visual": "star",
        "related": ["sirius", "orion-nebula"],
        "source": "https://science.nasa.gov/universe/stars/",
    },
    {
        "id": "milky-way", "category": "galaxies", "titleKey": "articleMilkyWayTitle",
        "summaryKey": "articleMilkyWaySummary", "factKey": "articleMilkyWayFact", "visual": "galaxy",
        "related": ["andromeda", "sagittarius-a"],
        "source": "https://science.nasa.gov/milky-way-galaxy/",
    },
    {
        "id": "andromeda", "category": "galaxies", "titleKey": "articleAndromedaTitle",
        "summaryKey": "articleAndromedaSummary", "factKey": "articleAndromedaFact", "visual": "galaxy",
        "related": ["milky-way", "hubble"],
        "source": "https://science.nasa.gov/universe/galaxies/andromeda/",
    },
    {
        "id": "sagittarius-a", "category": "black-holes", "titleKey": "articleSagittariusATitle",
        "summaryKey": "articleSagittariusASummary", "factKey": "articleSagittariusAFact", "visual": "blackhole",
        "related": ["milky-way", "black-holes"],
        "source": "https://science.nasa.gov/universe/black-holes/",
    },
    {
        "id": "black-holes", "category": "black-holes", "titleKey": "articleBlackHolesTitle",
        "summaryKey": "articleBlackHolesSummary", "factKey": "articleBlackHolesFact", "visual": "blackhole",
        "related": ["sagittarius-a", "cygnus-x1"],
        "source": "https://science.nasa.gov/universe/black-holes/",
    },
    {
        "id": "orion-nebula", "category": "nebulae", "titleKey": "articleOrionTitle",
        "summaryKey": "articleOrionSummary", "factKey": "articleOrionFact", "visual": "nebula",
        "related": ["life-of-stars", "webb"],
        "source": "https://science.nasa.gov/mission/webb/orion-nebula/",
    },
    {
        "id": "crab-nebula", "category": "nebulae", "titleKey": "articleCrabTitle",
        "summaryKey": "articleCrabSummary", "factKey": "articleCrabFact", "visual": "nebula",
        "related": ["life-of-stars", "webb"],
        "source": "https://science.nasa.gov/universe/nebulae/crab-nebula/",
    },
    {
        "id": "moon", "category": "moons", "titleKey": "articleMoonTitle",
        "summaryKey": "articleMoonSummary", "factKey": "articleMoonFact", "visual": "moon",
        "related": ["earth", "apollo11"],
        "source": "https://science.nasa.gov/moon/",
    },
    {
        "id": "ganymede", "category": "moons", "titleKey": "articleGanymedeTitle",
        "summaryKey": "articleGanymedeSummary", "factKey": "articleGanymedeFact", "visual": "moon",
        "related": ["jupiter", "solar-system"],
        "source": "https://science.nasa.gov/moons/jupiter-moons/ganymede/",
    },
    {
        "id": "asteroids", "category": "asteroids", "titleKey": "articleAsteroidsTitle",
        "summaryKey": "articleAsteroidsSummary", "factKey": "articleAsteroidFact", "visual": "asteroid",
        "related": ["ceres", "solar-system"],
        "source": "https://science.nasa.gov/asteroids/",
    },
    {
        "id": "ceres", "category": "asteroids", "titleKey": "articleCeresTitle",
        "summaryKey": "articleCeresSummary", "factKey": "articleCeresFact", "visual": "asteroid",
        "related": ["asteroids", "solar-system"],
        "source": "https://science.nasa.gov/dwarf-planets/ceres/",
    },
    {
        "id": "halley", "category": "comets", "titleKey": "articleHalleyTitle",
        "summaryKey": "articleHalleySummary", "factKey": "articleHalleyFact", "visual": "comet",
        "related": ["comets", "solar-system"],
        "source": "https://science.nasa.gov/solar-system/comets/halley/",
    },
    {
        "id": "comets", "category": "comets", "titleKey": "articleCometsTitle",
        "summaryKey": "articleCometsSummary", "factKey": "articleCometFact", "visual": "comet",
        "related": ["halley", "asteroids"],
        "source": "https://science.nasa.gov/solar-system/comets/",
    },
    {
        "id": "trappist-1", "category": "exoplanets", "titleKey": "articleTrappistTitle",
        "summaryKey": "articleTrappistSummary", "factKey": "articleTrappistFact", "visual": "exoplanet",
        "related": ["kepler-186f", "webb"],
        "source": "https://science.nasa.gov/exoplanet-catalog/trappist-1/",
    },
    {
        "id": "kepler-186f", "category": "exoplanets", "titleKey": "articleKeplerTitle",
        "summaryKey": "articleKeplerSummary", "factKey": "articleKeplerFact", "visual": "exoplanet",
        "related": ["trappist-1", "solar-system"],
        "source": "https://science.nasa.gov/exoplanet-catalog/kepler-186f/",
    },
    {
        "id": "apollo11", "category": "space-exploration", "titleKey": "articleApollo11Title",
        "summaryKey": "articleApollo11Summary", "factKey": "missionApollo11Discovery", "visual": "lander",
        "related": ["moon", "webb"],
        "source": "https://www.nasa.gov/mission/apollo-11/",
    },
    {
        "id": "webb", "category": "space-exploration", "titleKey": "articleWebbTitle",
        "summaryKey": "articleWebbSummary", "factKey": "missionWebbDiscovery", "visual": "telescope",
        "related": ["apollo11", "orion-nebula"],
        "source": "https://science.nasa.gov/mission/webb/",
    },
]
ARTICLE_IDS = [article["id"] for article in ENCYCLOPEDIA_ARTICLES]

DAILY_FACTS = [
    {"id": "sun-light", "textKey": "sunFact"},
    {"id": "earth-water", "textKey": "factEarthHighlight"},
    {"id": "mars-volcano", "textKey": "factMarsHighlight"},
    {"id": "jupiter-storm", "textKey": "factJupiterHighlight"},
    {"id": "neptune-winds", "textKey": "factNeptuneHighlight"},
    {"id": "voyager-interstellar", "textKey": "missionVoyager1Discovery"},
    {"id": "enceladus-plumes", "textKey": "missionCassiniDiscovery"},
]
FACT_IDS = [fact["id"] for fact in DAILY_FACTS]

DAILY_CHALLENGES = [
    {
        "id": "daily-quiz", "titleKey": "challengeQuizTitle",
        "descriptionKey": "challengeQuizDescription", "actionKey": "challengeQuizAction",
        "visual": "quiz",
    },
    {
        "id": "discover-planet", "titleKey": "challengePlanetTitle",
        "descriptionKey": "challengePlanetDescription", "actionKey": "challengePlanetAction",
        "visual": "planet",
    },
    {
        "id": "explore-mission", "titleKey": "challengeMissionTitle",
        "descriptionKey": "challengeMissionDescription", "actionKey": "challengeMissionAction",
        "visual": "mission",
    },
    {
        "id": "learn-space-fact", "titleKey": "challengeFactTitle",
        "descriptionKey": "challengeFactDescription", "actionKey": "challengeFactAction",
        "visual": "fact",
    },
    {
        "id": "complete-space-tour", "titleKey": "challengeTourTitle",
        "descriptionKey": "challengeTourDescription", "actionKey": "challengeTourAction",
        "visual": "tour",
    },
]
CHALLENGE_IDS = [challenge["id"] for challenge in DAILY_CHALLENGES]

# Browser-facing quiz content. The correct answer is included so the learner
# receives immediate feedback; the API independently verifies every answer.
QUIZ_QUESTIONS = {
    "beginner": [
        {
            "id": "b1", "questionKey": "quizQClosestPlanet", "explanationKey": "quizExplClosestPlanet",
            "options": [
                {"id": "b1a", "textKey": "planetVenus"},
                {"id": "b1b", "textKey": "planetMercury"},
                {"id": "b1c", "textKey": "planetEarth"},
                {"id": "b1d", "textKey": "planetMars"},
            ],
            "correct": "b1b",
        },
        {
            "id": "b2", "questionKey": "quizQRedPlanet", "explanationKey": "quizExplRedPlanet",
            "options": [
                {"id": "b2a", "textKey": "planetMars"},
                {"id": "b2b", "textKey": "planetVenus"},
                {"id": "b2c", "textKey": "planetJupiter"},
                {"id": "b2d", "textKey": "planetSaturn"},
            ],
            "correct": "b2a",
        },
        {
            "id": "b3", "questionKey": "quizQLargestPlanet", "explanationKey": "quizExplLargestPlanet",
            "options": [
                {"id": "b3a", "textKey": "planetSaturn"},
                {"id": "b3b", "textKey": "planetEarth"},
                {"id": "b3c", "textKey": "planetJupiter"},
                {"id": "b3d", "textKey": "planetNeptune"},
            ],
            "correct": "b3c",
        },
        {
            "id": "b4", "questionKey": "quizQPlanetCount", "explanationKey": "quizExplPlanetCount",
            "options": [
                {"id": "b4a", "textKey": "quizOptionSeven"},
                {"id": "b4b", "textKey": "quizOptionEight"},
                {"id": "b4c", "textKey": "quizOptionNine"},
                {"id": "b4d", "textKey": "quizOptionTen"},
            ],
            "correct": "b4b",
        },
        {
            "id": "b5", "questionKey": "quizQSunType", "explanationKey": "quizExplSunType",
            "options": [
                {"id": "b5a", "textKey": "quizOptionPlanet"},
                {"id": "b5b", "textKey": "quizOptionMoon"},
                {"id": "b5c", "textKey": "quizOptionAsteroid"},
                {"id": "b5d", "textKey": "quizOptionStar"},
            ],
            "correct": "b5d",
        },
        {
            "id": "b6", "questionKey": "quizQRings", "explanationKey": "quizExplRings",
            "options": [
                {"id": "b6a", "textKey": "planetSaturn"},
                {"id": "b6b", "textKey": "planetMars"},
                {"id": "b6c", "textKey": "planetMercury"},
                {"id": "b6d", "textKey": "planetVenus"},
            ],
            "correct": "b6a",
        },
    ],
    "intermediate": [
        {
            "id": "i1", "questionKey": "quizQLongestRotation", "explanationKey": "quizExplLongestRotation",
            "options": [
                {"id": "i1a", "textKey": "planetMercury"},
                {"id": "i1b", "textKey": "planetVenus"},
                {"id": "i1c", "textKey": "planetEarth"},
                {"id": "i1d", "textKey": "planetJupiter"},
            ],
            "correct": "i1b",
        },
        {
            "id": "i2", "questionKey": "quizQLargestMoon", "explanationKey": "quizExplLargestMoon",
            "options": [
                {"id": "i2a", "textKey": "quizOptionTitan"},
                {"id": "i2b", "textKey": "quizOptionMoon"},
                {"id": "i2c", "textKey": "quizOptionGanymede"},
                {"id": "i2d", "textKey": "quizOptionCallisto"},
            ],
            "correct": "i2c",
        },
        {
            "id": "i3", "questionKey": "quizQSeasonsCause", "explanationKey": "quizExplSeasonsCause",
            "options": [
                {"id": "i3a", "textKey": "quizOptionAxialTilt"},
                {"id": "i3b", "textKey": "quizOptionSolarDistance"},
                {"id": "i3c", "textKey": "quizOptionMoonPhases"},
                {"id": "i3d", "textKey": "quizOptionSolarFlares"},
            ],
            "correct": "i3a",
        },
        {
            "id": "i4", "questionKey": "quizQGreatRedSpot", "explanationKey": "quizExplGreatRedSpot",
            "options": [
                {"id": "i4a", "textKey": "planetSaturn"},
                {"id": "i4b", "textKey": "planetJupiter"},
                {"id": "i4c", "textKey": "planetNeptune"},
                {"id": "i4d", "textKey": "planetMars"},
            ],
            "correct": "i4b",
        },
        {
            "id": "i5", "questionKey": "quizQSunComposition", "explanationKey": "quizExplSunComposition",
            "options": [
                {"id": "i5a", "textKey": "quizOptionHydrogen"},
                {"id": "i5b", "textKey": "quizOptionOxygen"},
                {"id": "i5c", "textKey": "quizOptionIron"},
                {"id": "i5d", "textKey": "quizOptionCarbonDioxide"},
            ],
            "correct": "i5a",
        },
        {
            "id": "i6", "questionKey": "quizQMoonLanding", "explanationKey": "quizExplMoonLanding",
            "options": [
                {"id": "i6a", "textKey": "quizOptionVoyager1"},
                {"id": "i6b", "textKey": "quizOptionHubble"},
                {"id": "i6c", "textKey": "quizOptionApollo11"},
                {"id": "i6d", "textKey": "quizOptionCassini"},
            ],
            "correct": "i6c",
        },
    ],
    "advanced": [
        {
            "id": "a1", "questionKey": "quizQFasterWinds", "explanationKey": "quizExplFasterWinds",
            "options": [
                {"id": "a1a", "textKey": "planetNeptune"},
                {"id": "a1b", "textKey": "planetJupiter"},
                {"id": "a1c", "textKey": "planetEarth"},
                {"id": "a1d", "textKey": "planetSaturn"},
            ],
            "correct": "a1a",
        },
        {
            "id": "a2", "questionKey": "quizQSunCoreTemp", "explanationKey": "quizExplSunCoreTemp",
            "options": [
                {"id": "a2a", "textKey": "quizOption5500C"},
                {"id": "a2b", "textKey": "quizOption15MillionC"},
                {"id": "a2c", "textKey": "quizOption1MillionC"},
                {"id": "a2d", "textKey": "quizOption100ThousandC"},
            ],
            "correct": "a2b",
        },
        {
            "id": "a3", "questionKey": "quizQOuterFlyby", "explanationKey": "quizExplOuterFlyby",
            "options": [
                {"id": "a3a", "textKey": "quizOptionVoyager1"},
                {"id": "a3b", "textKey": "quizOptionVoyager2"},
                {"id": "a3c", "textKey": "quizOptionCassini"},
                {"id": "a3d", "textKey": "quizOptionNewHorizons"},
            ],
            "correct": "a3b",
        },
        {
            "id": "a4", "questionKey": "quizQStarEnergy", "explanationKey": "quizExplStarEnergy",
            "options": [
                {"id": "a4a", "textKey": "quizOptionChemicalBurning"},
                {"id": "a4b", "textKey": "quizOptionRadioactiveDecay"},
                {"id": "a4c", "textKey": "quizOptionHydrogenFusion"},
                {"id": "a4d", "textKey": "quizOptionGravityOnly"},
            ],
            "correct": "a4c",
        },
        {
            "id": "a5", "questionKey": "quizQWaterPlumes", "explanationKey": "quizExplWaterPlumes",
            "options": [
                {"id": "a5a", "textKey": "quizOptionEnceladus"},
                {"id": "a5b", "textKey": "quizOptionIo"},
                {"id": "a5c", "textKey": "quizOptionPhobos"},
                {"id": "a5d", "textKey": "quizOptionTriton"},
            ],
            "correct": "a5a",
        },
        {
            "id": "a6", "questionKey": "quizQSystemAge", "explanationKey": "quizExplSystemAge",
            "options": [
                {"id": "a6a", "textKey": "quizOption600MillionYears"},
                {"id": "a6b", "textKey": "quizOption4Point6BillionYears"},
                {"id": "a6c", "textKey": "quizOption13Point8BillionYears"},
                {"id": "a6d", "textKey": "quizOption100MillionYears"},
            ],
            "correct": "a6b",
        },
    ],
}


def quiz_answer_map():
    """Return the authoritative answer key used by the quiz API."""
    return {
        question["id"]: question["correct"]
        for questions in QUIZ_QUESTIONS.values()
        for question in questions
    }


def public_payload():
    """Return browser-safe content, keeping the API answer key separate."""
    return {
        "comparison": COMPARISON_BODIES,
        "missionFilters": MISSION_FILTERS,
        "missions": MISSIONS,
        "tourStops": TOUR_STOPS,
        "explorerPlanets": [
            body for body in COMPARISON_BODIES if body["id"] != "sun"
        ],
        "explorerLayers": EXPLORER_LAYERS,
        "earthLayers": EARTH_LAYERS,
        "planetLayers": PLANET_LAYERS,
        "quizQuestions": QUIZ_QUESTIONS,
        "quizDifficultyOrder": ["beginner", "intermediate", "advanced"],
        "encyclopediaCategories": ENCYCLOPEDIA_CATEGORIES,
        "encyclopediaArticles": ENCYCLOPEDIA_ARTICLES,
        "galaxyCategories": GALAXY_CATEGORIES,
        "galaxyObjects": GALAXY_OBJECTS,
        "dailyChallenges": DAILY_CHALLENGES,
        "dailyFacts": DAILY_FACTS,
    }


def js_strings():
    """Every module-facing string, translated with the active language."""
    return {
        "hubEyebrow": gettext("Interactive science deck"),
        "hubTitle": gettext("Explore the universe, layer by layer"),
        "hubDescription": gettext(
            "Compare worlds, follow real missions, inspect planetary layers, test your knowledge and take a guided tour."
        ),
        "tabCompare": gettext("Comparison"),
        "tabMissions": gettext("Missions"),
        "tabExplorer": gettext("3D Explorer"),
        "tabQuiz": gettext("Quiz"),
        "tabTours": gettext("Guided Tours"),
        "hubLoading": gettext("Preparing the science deck…"),
        "hubError": gettext("The exploration modules could not be loaded."),
        "hubRetry": gettext("Try again"),
        "focusInWorld": gettext("Focus in 3D World"),
        "focusInExplorer": gettext("Open in 3D Explorer"),

        # Planet comparison.
        "compareTitle": gettext("Planet Comparison"),
        "compareSubtitle": gettext(
            "Choose two or three bodies and explore their measured properties side by side."
        ),
        "compareSelection": gettext("SELECTED BODIES"),
        "compareNeedTwo": gettext("Select at least two bodies to build a comparison."),
        "compareMaxSelected": gettext("You can compare up to three bodies at once."),
        "compareMetricLabel": gettext("COMPARE METRIC"),
        "compareChartTitle": gettext("Interactive measurement chart"),
        "compareVisualTitle": gettext("Relative scale and scientific values"),
        "compareLogScale": gettext(
            "Bars use a logarithmic scale so very different magnitudes remain readable."
        ),
        "compareSunOrbitNote": gettext(
            "The Sun is the centre of this system, so it has no orbital period around it."
        ),
        "compareDiameter": gettext("Diameter"),
        "compareMass": gettext("Mass"),
        "compareGravity": gettext("Surface gravity"),
        "compareTemperature": gettext("Mean temperature"),
        "compareRotation": gettext("Rotation period"),
        "compareOrbit": gettext("Orbital period"),
        "compareMoons": gettext("Known moons"),
        "compareValueUnitKm": gettext("km"),
        "compareValueUnitKg": gettext("kg"),
        "compareValueUnitMs2": gettext("m/s²"),
        "compareValueUnitC": gettext("°C"),
        "compareValueUnitHours": gettext("hours"),
        "compareValueUnitDays": gettext("days"),
        "compareRetrograde": gettext("retrograde"),
        "compareSelectedCount": gettext("chosen"),

        # Space missions.
        "missionsTitle": gettext("Space Missions"),
        "missionsSubtitle": gettext(
            "Verified missions that transformed our understanding of the Solar System and beyond."
        ),
        "missionsSearch": gettext("Search missions, targets or discoveries"),
        "missionsAllTargets": gettext("All targets"),
        "missionsTargetFilter": gettext("FILTER BY OBJECT"),
        "missionFilterMoon": gettext("The Moon"),
        "missionFilterDeepSpace": gettext("Deep space"),
        "missionsEmpty": gettext("No missions match this filter. Try another object or search term."),
        "missionsCount": gettext("missions shown"),
        "missionsLaunch": gettext("LAUNCH"),
        "missionsStatus": gettext("STATUS"),
        "missionsTarget": gettext("OBJECT STUDIED"),
        "missionsGoal": gettext("GOAL"),
        "missionsDiscovery": gettext("KEY DISCOVERY"),
        "missionsSource": gettext("Verified source"),
        "missionsNoFocus": gettext("No matching body in this 3D scene"),
        "missionStatusActive": gettext("Active"),
        "missionStatusCompleted": gettext("Completed"),
        "missionStatusExtended": gettext("Extended mission"),
        "missionVoyager1Goal": gettext(
            "Study the outer planets and then explore the boundary where the solar wind meets interstellar space."
        ),
        "missionVoyager1Discovery": gettext(
            "Revealed detailed images of Jupiter and Saturn and became the first spacecraft to enter interstellar space."
        ),
        "missionVoyager2Goal": gettext(
            "Survey Jupiter, Saturn, Uranus and Neptune in one grand tour of the outer planets."
        ),
        "missionVoyager2Discovery": gettext(
            "Provided the only close-up observations of Uranus and Neptune and confirmed active Neptune winds."
        ),
        "missionApollo11Goal": gettext(
            "Land the first humans on the Moon and return them safely to Earth."
        ),
        "missionApollo11Discovery": gettext(
            "Returned lunar rocks and proved that humans could work on another world."
        ),
        "missionParkerGoal": gettext(
            "Travel through the Sun's corona to investigate how the solar wind is heated and accelerated."
        ),
        "missionParkerDiscovery": gettext(
            "Found switchbacks in the solar wind and showed that the corona is hotter than the visible surface."
        ),
        "missionWebbGoal": gettext(
            "Observe the first galaxies, star-forming regions and exoplanet atmospheres in infrared light."
        ),
        "missionWebbDiscovery": gettext(
            "Has identified surprisingly early massive galaxies and detailed molecular signatures in exoplanet atmospheres."
        ),
        "missionHubbleGoal": gettext(
            "Observe the universe from above Earth's atmosphere across visible and ultraviolet wavelengths."
        ),
        "missionHubbleDiscovery": gettext(
            "Helped measure the expansion rate of the universe and documented star formation in unprecedented detail."
        ),
        "missionPerseveranceGoal": gettext(
            "Explore Jezero Crater for signs of ancient microbial life and cache samples for future return."
        ),
        "missionPerseveranceDiscovery": gettext(
            "Confirmed that Jezero held a long-lived lake and recorded organic molecules in Martian rocks."
        ),
        "missionCuriosityGoal": gettext(
            "Determine whether Mars ever had environments capable of supporting microbial life."
        ),
        "missionCuriosityDiscovery": gettext(
            "Found evidence of ancient lakes, organic molecules and seasonal methane variations in Gale Crater."
        ),
        "missionCassiniGoal": gettext(
            "Study Saturn, its rings and its moons, with a dedicated landing on Titan by Huygens."
        ),
        "missionCassiniDiscovery": gettext(
            "Discovered water plumes on Enceladus and revealed Titan's lakes of liquid methane."
        ),
        "missionNewHorizonsGoal": gettext(
            "Map Pluto and then investigate worlds in the distant Kuiper Belt."
        ),
        "missionNewHorizonsDiscovery": gettext(
            "Revealed Pluto's mountains, nitrogen glaciers and the surprisingly complex shape of Arrokoth."
        ),
        "missionJunoGoal": gettext(
            "Measure Jupiter's gravity, magnetic field and deep atmosphere from a polar orbit."
        ),
        "missionJunoDiscovery": gettext(
            "Found that Jupiter's storms extend far below the cloud tops and that its core may be diluted."
        ),
        "missionMessengerGoal": gettext(
            "Map Mercury's surface, composition and magnetic field from orbit."
        ),
        "missionMessengerDiscovery": gettext(
            "Confirmed water ice in permanently shadowed polar craters and measured Mercury's shrinking crust."
        ),

        # 3D planet explorer.
        "explorerTitle": gettext("3D Planet Explorer"),
        "explorerSubtitle": gettext(
            "Rotate a planet, zoom in and reveal the layers beneath its surface."
        ),
        "explorerSelectPlanet": gettext("Planet"),
        "explorerLayer": gettext("LAYER"),
        "explorerControls": gettext("CONTROLS"),
        "explorerLive": gettext("LIVE"),
        "explorerCutaway": gettext("CROSS-SECTION"),
        "explorerSurfaceView": gettext("SURFACE VIEW"),
        "explorerProfileLabel": gettext("Planet profile"),
        "explorerPlanetTypeLabel": gettext("Planet type"),
        "explorerDistanceSun": gettext("Distance from Sun"),
        "explorerAutoRotate": gettext("Auto-rotate"),
        "explorerZoom": gettext("Zoom"),
        "explorerReset": gettext("Reset view"),
        "explorerLoading": gettext("Loading planet surface…"),
        "explorerError": gettext("3D rendering is unavailable on this device."),
        "explorerTextureErrorTitle": gettext("Planet surface unavailable"),
        "explorerTextureError": gettext(
            "The planet surface could not be loaded. Check your connection and try again."
        ),
        "explorerRetry": gettext("Retry"),
        "explorerHint": gettext("Drag to rotate · scroll or pinch to zoom"),
        "explorerTab": gettext("3D Explorer"),
        "explorerCanvasAria": gettext("Interactive 3D planet model"),
        "explorerZoomLevel": gettext("Planet zoom level"),
        "stopRotation": gettext("Stop rotation"),
        "worldTitle": gettext("The NOVA World"),
        "explorerLayerInfo": gettext("LAYER INFORMATION"),
        "explorerEarthLayers": gettext("Earth's interior has four distinct layers."),
        "explorerAtmosphere": gettext("Atmosphere"),
        "explorerAtmosphereDesc": gettext(
            "A thin envelope of gases held by gravity. It regulates temperature, carries weather and, on some worlds, shields the surface from radiation."
        ),
        "explorerSurface": gettext("Surface"),
        "explorerSurfaceDesc": gettext(
            "The visible outer shell. Rocky planets have solid crust, while giant planets fade gradually into deeper atmospheric layers."
        ),
        "explorerCore": gettext("Core"),
        "explorerCoreDesc": gettext(
            "The dense central region. It may be metallic or rocky and helps generate magnetic fields on some planets."
        ),
        "explorerEarthInnerCore": gettext("Inner core"),
        "explorerEarthInnerCoreDesc": gettext(
            "A solid iron–nickel sphere about 1,220 km in radius. Extreme pressure keeps it solid despite temperatures near 5,400°C."
        ),
        "explorerEarthOuterCore": gettext("Outer core"),
        "explorerEarthOuterCoreDesc": gettext(
            "A liquid iron–nickel layer about 2,200 km thick. Its moving metal generates Earth's magnetic field."
        ),
        "explorerEarthMantle": gettext("Mantle"),
        "explorerEarthMantleDesc": gettext(
            "A thick silicate layer about 2,900 km deep. Slow convection moves tectonic plates over millions of years."
        ),
        "explorerEarthCrust": gettext("Crust"),
        "explorerEarthCrustDesc": gettext(
            "Earth's thin, solid outer shell, averaging only 15–20 km thick. It forms the continents and ocean floors."
        ),
        "explorerApproximateModel": gettext("Approximate model."),
        "explorerSolidIronCore": gettext("Solid iron core"),
        "explorerLiquidIronCore": gettext("Liquid iron core"),
        "explorerSilicateMantle": gettext("Silicate mantle"),
        "explorerRockyCrust": gettext("Rocky crust"),
        "explorerBasalticCrust": gettext("Basaltic crust"),
        "explorerIronSulfideCore": gettext("Iron-sulfide core"),
        "explorerDilutedCore": gettext("Diluted core"),
        "explorerMetallicHydrogen": gettext("Metallic hydrogen"),
        "explorerMolecularHydrogen": gettext("Molecular hydrogen"),
        "explorerCloudLayers": gettext("Cloud layers"),
        "explorerRockyCore": gettext("Rocky core"),
        "explorerIonicWaterMantle": gettext("Ionic water mantle"),
        "explorerGasEnvelope": gettext("Gas envelope"),
        "explorerMercuryCoreDesc": gettext(
            "A solid iron inner core beneath a deep liquid metal layer. Mercury's core fills most of the planet's radius."
        ),
        "explorerMercuryOuterCoreDesc": gettext(
            "A liquid iron shell around the inner core. Its circulation still drives Mercury's weak global magnetic field."
        ),
        "explorerMercuryMantleDesc": gettext(
            "A relatively thin silicate mantle separating the metallic core from the cratered surface."
        ),
        "explorerMercuryCrustDesc": gettext(
            "A heavily cratered crust shaped by early volcanic plains and billions of years of impacts."
        ),
        "explorerVenusCoreDesc": gettext(
            "A large iron core. Venus has no strong global magnetic field, so the state and circulation of its core remain modeled."
        ),
        "explorerVenusMantleDesc": gettext(
            "A thick silicate mantle linked to widespread volcanism and possible rising mantle plumes."
        ),
        "explorerVenusCrustDesc": gettext(
            "A basaltic crust beneath a dense carbon-dioxide atmosphere and an extremely hot surface."
        ),
        "explorerMarsCoreDesc": gettext(
            "A core rich in iron and sulfur, probably partly molten. Seismic data still leave its exact structure uncertain."
        ),
        "explorerMarsMantleDesc": gettext(
            "A silicate mantle that fed ancient volcanism and may still host limited slow convection."
        ),
        "explorerMarsCrustDesc": gettext(
            "A basaltic crust thicker than Earth's, forming highlands, giant volcanoes and deep canyon systems."
        ),
        "explorerJupiterCoreDesc": gettext(
            "A central blend of heavy elements and hydrogen rather than a sharply bounded rock core."
        ),
        "explorerJupiterMetallicDesc": gettext(
            "A deep electrically conducting hydrogen layer that generates Jupiter's powerful magnetic field."
        ),
        "explorerJupiterMolecularDesc": gettext(
            "A thick molecular-hydrogen envelope that gradually changes into metallic hydrogen at depth."
        ),
        "explorerJupiterCloudsDesc": gettext(
            "Ammonia and ammonium-sulfide cloud bands above the deeper hydrogen atmosphere."
        ),
        "explorerSaturnCoreDesc": gettext(
            "A central heavy-element core mixed with hydrogen and helium; its exact mass is model dependent."
        ),
        "explorerSaturnMetallicDesc": gettext(
            "A conducting metallic-hydrogen layer where helium droplets rain downward and release heat."
        ),
        "explorerSaturnMolecularDesc": gettext(
            "A molecular-hydrogen and helium envelope surrounding the metallic interior."
        ),
        "explorerSaturnCloudsDesc": gettext(
            "Pale ammonia-cloud bands high above Saturn's deep, slowly layered atmosphere."
        ),
        "explorerUranusCoreDesc": gettext(
            "A rock-rich central core. Ice-giant models differ on its size and composition."
        ),
        "explorerUranusMantleDesc": gettext(
            "A hot water–ammonia–methane layer, likely ionic or superionic, surrounding the core."
        ),
        "explorerUranusEnvelopeDesc": gettext(
            "A hydrogen–helium envelope that gradually blends into the deep ionic mantle."
        ),
        "explorerUranusAtmosphereDesc": gettext(
            "A methane-rich atmosphere that absorbs red light and gives Uranus its pale cyan color."
        ),
        "explorerNeptuneCoreDesc": gettext(
            "A rock-rich central core. Its mass and depth are not tightly constrained by observations."
        ),
        "explorerNeptuneMantleDesc": gettext(
            "A hot ionic water–ammonia–methane layer that helps explain Neptune's strong internal heat flow."
        ),
        "explorerNeptuneEnvelopeDesc": gettext(
            "A hydrogen–helium envelope over the deep ionic mantle, feeding the planet's fast winds."
        ),
        "explorerNeptuneAtmosphereDesc": gettext(
            "A methane-rich atmosphere with dark storms and the fastest winds measured in the Solar System."
        ),

        # Solar system quiz.
        "quizTitle": gettext("Solar System Quiz"),
        "quizSubtitle": gettext(
            "Five random questions from each difficulty. Explanations turn every answer into a learning moment."
        ),
        "quizDifficulty": gettext("DIFFICULTY"),
        "quizBeginner": gettext("Beginner"),
        "quizIntermediate": gettext("Intermediate"),
        "quizAdvanced": gettext("Advanced"),
        "quizStart": gettext("Start quiz"),
        "quizProgress": gettext("QUESTION"),
        "quizCorrect": gettext("Correct!"),
        "quizIncorrect": gettext("Not quite."),
        "quizCorrectAnswer": gettext("Correct answer"),
        "quizExplanation": gettext("WHY"),
        "quizNext": gettext("Next question"),
        "quizShowResult": gettext("Show result"),
        "quizScore": gettext("SCORE"),
        "quizCorrectAnswers": gettext("correct answers"),
        "quizTime": gettext("TIME"),
        "quizXpEarned": gettext("XP earned"),
        "quizSaved": gettext("Saved to your NOVA profile"),
        "quizUnsaved": gettext(
            "This result is shown on this device only. Sign in to save it and earn XP."
        ),
        "quizSignInToSave": gettext("Sign in to save results"),
        "quizSaveError": gettext(
            "We could not save this attempt. Your score is shown, but no result or XP was recorded."
        ),
        "quizRetry": gettext("Retry saving"),
        "quizSaving": gettext("Saving result…"),
        "quizReplay": gettext("Play again"),
        "quizChangeDifficulty": gettext("Change difficulty"),
        "quizHistoryTitle": gettext("Your saved results"),
        "quizHistoryEmpty": gettext("No saved quiz attempts yet. Complete a quiz to see it here."),
        "quizHistoryError": gettext("Saved results could not be loaded."),
        "quizLoadingHistory": gettext("Loading saved results…"),
        "quizResultTitle": gettext("Mission debrief"),
        "quizResultPerfect": gettext("Perfect orbit — flawless navigation!"),
        "quizResultStrong": gettext("Strong performance, explorer."),
        "quizResultLearning": gettext("Every answer is data. Try another run."),
        "quizAttempt": gettext("Attempt"),
        "quizChooseDifficulty": gettext("Choose a difficulty to begin."),
        "quizAnswerLabel": gettext("Answer option"),
        "quizQClosestPlanet": gettext("Which planet is closest to the Sun?"),
        "quizExplClosestPlanet": gettext(
            "Mercury orbits at an average distance of about 58 million kilometres from the Sun."
        ),
        "quizQRedPlanet": gettext("Which planet is known as the Red Planet?"),
        "quizExplRedPlanet": gettext(
            "Iron oxide minerals give Mars its reddish colour."
        ),
        "quizQLargestPlanet": gettext("Which is the largest planet in the Solar System?"),
        "quizExplLargestPlanet": gettext(
            "Jupiter's diameter is about 139,820 km, more than eleven times Earth's."
        ),
        "quizQPlanetCount": gettext("How many major planets orbit the Sun?"),
        "quizExplPlanetCount": gettext(
            "The Solar System has eight major planets, from Mercury to Neptune."
        ),
        "quizQSunType": gettext("What kind of object is the Sun?"),
        "quizExplSunType": gettext(
            "The Sun is a G-type main-sequence star that produces energy by nuclear fusion."
        ),
        "quizQRings": gettext("Which planet is best known for its bright ring system?"),
        "quizExplRings": gettext(
            "Saturn's rings are made mostly of water ice particles ranging from dust to house-sized chunks."
        ),
        "quizQLongestRotation": gettext("Which planet has the slowest rotation around its axis?"),
        "quizExplLongestRotation": gettext(
            "Venus rotates once in about 243 Earth days, slower than it orbits the Sun."
        ),
        "quizQLargestMoon": gettext("Which is the largest moon in the Solar System?"),
        "quizExplLargestMoon": gettext(
            "Ganymede, a moon of Jupiter, is larger than the planet Mercury."
        ),
        "quizQSeasonsCause": gettext("What mainly causes seasons on Earth?"),
        "quizExplSeasonsCause": gettext(
            "Earth's 23.4° axial tilt changes how sunlight is distributed through the year."
        ),
        "quizQGreatRedSpot": gettext("Which planet has the Great Red Spot?"),
        "quizExplGreatRedSpot": gettext(
            "The Great Red Spot is a giant storm in Jupiter's atmosphere observed for centuries."
        ),
        "quizQSunComposition": gettext("What is the main element in the Sun?"),
        "quizExplSunComposition": gettext(
            "Hydrogen makes up most of the Sun's mass; helium is the second most abundant element."
        ),
        "quizQMoonLanding": gettext("Which mission first landed humans on the Moon?"),
        "quizExplMoonLanding": gettext(
            "Apollo 11 landed Neil Armstrong and Buzz Aldrin on the Moon in July 1969."
        ),
        "quizQFasterWinds": gettext("Which planet has the fastest measured winds?"),
        "quizExplFasterWinds": gettext(
            "Winds on Neptune can exceed 2,000 km/h despite its great distance from the Sun."
        ),
        "quizQSunCoreTemp": gettext("What is the approximate temperature of the Sun's core?"),
        "quizExplSunCoreTemp": gettext(
            "The core reaches about 15 million °C, hot enough for hydrogen fusion."
        ),
        "quizQOuterFlyby": gettext("Which spacecraft first flew by both Uranus and Neptune?"),
        "quizExplOuterFlyby": gettext(
            "Voyager 2 is the only spacecraft to have visited all four giant planets."
        ),
        "quizQStarEnergy": gettext("What is the main energy source of a star like the Sun?"),
        "quizExplStarEnergy": gettext(
            "Hydrogen nuclei fuse into helium in the core, releasing energy from the mass difference."
        ),
        "quizQWaterPlumes": gettext("Which moon emits plumes of water vapour from an icy ocean?"),
        "quizExplWaterPlumes": gettext(
            "Cassini observed plumes erupting from cracks near Enceladus's south pole."
        ),
        "quizQSystemAge": gettext("What is the approximate age of the Solar System?"),
        "quizExplSystemAge": gettext(
            "Radiometric dating of meteorites places the Solar System's age at about 4.6 billion years."
        ),
        "quizOptionSeven": gettext("Seven"),
        "quizOptionEight": gettext("Eight"),
        "quizOptionNine": gettext("Nine"),
        "quizOptionTen": gettext("Ten"),
        "quizOptionPlanet": gettext("A planet"),
        "quizOptionMoon": gettext("A moon"),
        "quizOptionAsteroid": gettext("An asteroid"),
        "quizOptionStar": gettext("A star"),
        "quizOptionTitan": gettext("Titan"),
        "quizOptionGanymede": gettext("Ganymede"),
        "quizOptionCallisto": gettext("Callisto"),
        "quizOptionAxialTilt": gettext("Earth's axial tilt"),
        "quizOptionSolarDistance": gettext("Changing distance from the Sun"),
        "quizOptionMoonPhases": gettext("The phases of the Moon"),
        "quizOptionSolarFlares": gettext("Solar flares"),
        "quizOptionHydrogen": gettext("Hydrogen"),
        "quizOptionOxygen": gettext("Oxygen"),
        "quizOptionIron": gettext("Iron"),
        "quizOptionCarbonDioxide": gettext("Carbon dioxide"),
        "quizOptionApollo11": gettext("Apollo 11"),
        "quizOptionVoyager1": gettext("Voyager 1"),
        "quizOptionVoyager2": gettext("Voyager 2"),
        "quizOptionCassini": gettext("Cassini"),
        "quizOptionNewHorizons": gettext("New Horizons"),
        "quizOptionHubble": gettext("Hubble"),
        "quizOption5500C": gettext("About 5,500°C"),
        "quizOption15MillionC": gettext("About 15 million°C"),
        "quizOption1MillionC": gettext("About 1 million°C"),
        "quizOption100ThousandC": gettext("About 100,000°C"),
        "quizOptionChemicalBurning": gettext("Chemical burning"),
        "quizOptionRadioactiveDecay": gettext("Radioactive decay"),
        "quizOptionHydrogenFusion": gettext("Hydrogen fusion into helium"),
        "quizOptionGravityOnly": gettext("Gravity alone"),
        "quizOptionEnceladus": gettext("Enceladus"),
        "quizOptionIo": gettext("Io"),
        "quizOptionPhobos": gettext("Phobos"),
        "quizOptionTriton": gettext("Triton"),
        "quizOption600MillionYears": gettext("About 600 million years"),
        "quizOption4Point6BillionYears": gettext("About 4.6 billion years"),
        "quizOption13Point8BillionYears": gettext("About 13.8 billion years"),
        "quizOption100MillionYears": gettext("About 100 million years"),

        # Guided tours.
        "toursTitle": gettext("Guided Space Tours"),
        "toursSubtitle": gettext(
            "Travel from the Sun to Neptune with a scientific guide at every stop."
        ),
        "tourStopsLabel": gettext("TOUR STOPS"),
        "tourCurrentStop": gettext("CURRENT STOP"),
        "tourExplanation": gettext("SCIENTIFIC EXPLANATION"),
        "tourFact": gettext("INTERESTING FACT"),
        "tourPrevious": gettext("Previous"),
        "tourNext": gettext("Next stop"),
        "tourPause": gettext("Pause"),
        "tourContinue": gettext("Continue"),
        "tourJump": gettext("Jump to any stop"),
        "tourAutoAdvance": gettext("Auto-advance in"),
        "tourPaused": gettext("Tour paused"),
        "tourComplete": gettext("Tour complete"),
        "tourCompleteMessage": gettext(
            "You travelled from the Sun to Neptune and revisited the eight planets. The camera is now at the edge of the planetary system."
        ),
        "tourReplay": gettext("Restart tour"),
        "tourLoading": gettext("Preparing the route…"),
        "tourEmpty": gettext("No tour stops are available right now."),
        "tourFocusHint": gettext("The 3D World camera follows each stop automatically."),

        # Mission history and imagery.
        "missionsHistory": gettext("HISTORY"),
        "missionVoyager1History": gettext(
            "Launched in 1977, Voyager 1 flew past Jupiter and Saturn before crossing into interstellar space in 2012."
        ),
        "missionVoyager2History": gettext(
            "Launched weeks before Voyager 1, Voyager 2 remains the only spacecraft to visit all four giant planets."
        ),
        "missionApollo11History": gettext(
            "Apollo 11 was the culmination of the race to land people on the Moon before the end of the 1960s."
        ),
        "missionParkerHistory": gettext(
            "Named after physicist Eugene Parker, the probe launched in 2018 to make the first dive through the Sun's corona."
        ),
        "missionSolarOrbiterHistory": gettext(
            "Launched in 2020 as an ESA–NASA partnership, it uses repeated gravity assists to tilt its orbit over the Sun's poles."
        ),
        "missionSolarOrbiterGoal": gettext(
            "Observe the Sun's magnetic field and polar regions in close detail, linking the surface to the solar wind."
        ),
        "missionSolarOrbiterDiscovery": gettext(
            "Has returned the first close-up images of the Sun's poles and revealed fine structures in the solar corona."
        ),
        "missionWebbHistory": gettext(
            "Developed by NASA, ESA and CSA, Webb unfolded its 6.5-metre mirror after launch and began science operations in 2022."
        ),
        "missionHubbleHistory": gettext(
            "Hubble was deployed from Space Shuttle Discovery in 1990 and later serviced five times by astronauts."
        ),
        "missionPerseveranceHistory": gettext(
            "Perseverance landed in Jezero Crater in 2021 carrying the Ingenuity helicopter and a system for caching rock samples."
        ),
        "missionCuriosityHistory": gettext(
            "Curiosity used a sky-crane landing in Gale Crater in 2012 to begin a long survey of Martian habitability."
        ),
        "missionCassiniHistory": gettext(
            "Cassini reached Saturn in 2004 and spent 13 years in orbit before a deliberate plunge into the planet in 2017."
        ),
        "missionNewHorizonsHistory": gettext(
            "New Horizons launched in 2006, flew past Pluto in 2015 and later visited the Kuiper Belt object Arrokoth."
        ),
        "missionJunoHistory": gettext(
            "Juno entered orbit around Jupiter in 2016 on a highly elliptical path designed to limit radiation exposure."
        ),
        "missionMessengerHistory": gettext(
            "MESSENGER launched in 2004, orbited Mercury from 2011 and ended in a controlled impact in 2015."
        ),

        # Personal space experience shell.
        "spaceHubEyebrow": gettext("Personal space experience"),
        "spaceHubTitle": gettext("Your mission control for learning space"),
        "spaceHubDescription": gettext(
            "Track real progress, save discoveries, practise daily and travel beyond the planets."
        ),
        "spaceLoading": gettext("Loading your space data…"),
        "spaceError": gettext("We could not load this section."),
        "spaceRetry": gettext("Try again"),
        "spaceSignInTitle": gettext("Sign in to open your space profile"),
        "spaceSignInText": gettext(
            "Your profile, library, challenges and learning analytics are saved to your NOVA account."
        ),
        "spaceSignInAction": gettext("Sign in"),
        "tabProfile": gettext("My Space Profile"),
        "tabBadges": gettext("Achievements"),
        "tabLibrary": gettext("Space Library"),
        "tabChallenges": gettext("Daily Challenges"),
        "tabEncyclopedia": gettext("Encyclopedia"),
        "tabAnalytics": gettext("Analytics"),
        "tabGalaxy": gettext("Galaxy Explorer"),

        # My Space Profile.
        "profileTitle": gettext("My Space Profile"),
        "profileSubtitle": gettext(
            "Everything here comes from saved NOVA records — no demo numbers."
        ),
        "profileLevel": gettext("LEVEL"),
        "profileXp": gettext("TOTAL XP"),
        "profileRank": gettext("LEADERBOARD RANK"),
        "profileStreak": gettext("DAILY STREAK"),
        "profileChallengeStreak": gettext("Challenge streak"),
        "profileNextLevel": gettext("Next level"),
        "profileNextLevelNote": gettext("Earn %(xp)s more XP to reach level %(level)s."),
        "challengesStreak": gettext("Challenge streak"),
        "profileStudiedBodies": gettext("Studied bodies"),
        "profileCompletedTours": gettext("Completed tours"),
        "profileQuizResults": gettext("Quiz results"),
        "profileBadgesEarned": gettext("Badges earned"),
        "profileLearningEvents": gettext("Learning events"),
        "profileOverallProgress": gettext("Overall learning progress"),
        "profileProgressFormula": gettext(
            "Calculated from studied planets, missions, deep-space objects, tour completions and quiz mastery."
        ),
        "profileRecentActivity": gettext("Recent activity"),
        "profileEmpty": gettext(
            "Your journey starts with one observation. Open the Encyclopedia or Galaxy Explorer to record your first discovery."
        ),
        "profileSignInRequired": gettext("Sign in to see your personal space data."),
        "profileNoTours": gettext("No guided tours completed yet."),
        "profileNoQuizzes": gettext("No quiz results saved yet."),
        "profileNoBadges": gettext("No badges earned yet."),
        "profileNoActivity": gettext("No saved activity yet."),

        # Achievements & badges.
        "badgesTitle": gettext("Achievements & Badges"),
        "badgesSubtitle": gettext("Seven explorer milestones that unlock through real actions."),
        "badgesEarned": gettext("Earned"),
        "badgesLocked": gettext("Locked"),
        "badgesProgress": gettext("PROGRESS"),
        "badgesRequirement": gettext("REQUIREMENT"),
        "badgesNextTitle": gettext("Closest badge"),
        "badgesNextNote": gettext("Only %(remaining)s left for %(name)s."),
        "badgesNextEmpty": gettext("Every badge has been earned."),
        "badgesEmpty": gettext("No active badges are configured."),
        "badgesSignInRequired": gettext("Sign in to see your badge progress."),

        # Space Library.
        "libraryTitle": gettext("Space Library"),
        "librarySubtitle": gettext(
            "Bookmarks and notes saved to your account and searchable in every language view."
        ),
        "librarySearch": gettext("Search your library"),
        "libraryAll": gettext("All items"),
        "libraryPlanetFavorites": gettext("Favorite Planets"),
        "libraryMissionFavorites": gettext("Favorite Missions"),
        "librarySavedArticles": gettext("Saved Articles"),
        "librarySavedDiscoveries": gettext("Saved Discoveries"),
        "libraryPersonalNotes": gettext("Personal Notes"),
        "libraryAddNote": gettext("Add a note"),
        "libraryNoteTitle": gettext("Note title"),
        "libraryNoteBody": gettext("Your note"),
        "librarySaveNote": gettext("Save note"),
        "libraryDelete": gettext("Remove"),
        "libraryEmpty": gettext(
            "Nothing saved here yet. Use Save on an article, mission or deep-space object."
        ),
        "librarySaved": gettext("Saved to your library"),
        "libraryRemoved": gettext("Removed from your library"),
        "librarySignInRequired": gettext("Sign in to save items to your library."),

        # Daily challenges.
        "challengesTitle": gettext("Daily Space Challenges"),
        "challengesSubtitle": gettext(
            "Five dated tasks. Each one can be completed once per local day."
        ),
        "challengesDate": gettext("TODAY"),
        "challengesCompleted": gettext("Completed"),
        "challengesAvailable": gettext("Available"),
        "challengesLocked": gettext("Finish the requirement first"),
        "challengesComplete": gettext("Complete challenge"),
        "challengesView": gettext("Open challenge"),
        "challengesXp": gettext("+%(count)s XP"),
        "challengesEmpty": gettext("No challenges are configured."),
        "challengesSignInRequired": gettext("Sign in to complete daily challenges."),
        "challengeQuizTitle": gettext("Daily Quiz"),
        "challengeQuizDescription": gettext(
            "Score at least 80% in the Solar System Quiz today."
        ),
        "challengeQuizAction": gettext("Open quiz"),
        "challengePlanetTitle": gettext("Discover a Planet"),
        "challengePlanetDescription": gettext(
            "Open the target planet and record it as studied."
        ),
        "challengePlanetAction": gettext("Mark as studied"),
        "challengeMissionTitle": gettext("Explore a Mission"),
        "challengeMissionDescription": gettext(
            "Inspect today's mission and record it as explored."
        ),
        "challengeMissionAction": gettext("Mark as explored"),
        "challengeFactTitle": gettext("Learn a Space Fact"),
        "challengeFactDescription": gettext("Read today's verified fact and log it."),
        "challengeFactAction": gettext("Log this fact"),
        "challengeTourTitle": gettext("Complete a Space Tour"),
        "challengeTourDescription": gettext(
            "Finish a guided tour route and record the completion."
        ),
        "challengeTourAction": gettext("Record completion"),

        # Encyclopedia UI and categories.
        "encyclopediaTitle": gettext("Space Encyclopedia"),
        "encyclopediaSubtitle": gettext(
            "Ten categories of verified knowledge with bookmarks and related objects."
        ),
        "encyclopediaSearch": gettext("Search articles, facts and objects"),
        "encyclopediaAllCategories": gettext("All categories"),
        "encyclopediaEmpty": gettext("No articles match this search."),
        "encyclopediaRead": gettext("Read article"),
        "encyclopediaSave": gettext("Bookmark"),
        "encyclopediaStudied": gettext("Mark as studied"),
        "encyclopediaFacts": gettext("INTERESTING FACTS"),
        "encyclopediaRelated": gettext("RELATED OBJECTS"),
        "encyclopediaSources": gettext("TRUSTED SOURCES"),
        "encyclopediaSignInRequired": gettext("Sign in to bookmark articles."),

        # Public NASA science feed (additive, never a replacement for the catalog).
        "scienceFeedTitle": gettext("Latest from NASA Science"),
        "scienceFeedSubtitle": gettext(
            "NASA Science headlines are provided by the agency and cached on this server; NOVA does not rewrite their publication times."
        ),
        "scienceFeedLoading": gettext("Loading NASA headlines…"),
        "scienceFeedStatus": gettext("Feed status"),
        "scienceFeedLive": gettext("Live from NASA"),
        "scienceFeedCached": gettext("Cached copy"),
        "scienceFeedFallback": gettext("Science feed temporarily unavailable"),
        "scienceFeedError": gettext("The science feed could not be loaded right now."),
        "scienceFeedEmpty": gettext("No NASA headlines are available right now."),
        "scienceFeedPublished": gettext("Published"),
        "scienceFeedSourceUpdated": gettext("NASA feed updated"),
        "scienceFeedRetrieved": gettext("Retrieved"),
        "scienceFeedRead": gettext("Read at NASA"),
        "scienceFeedSource": gettext("Source: %(source)s"),

        "encyclopediaSolarSystem": gettext("Solar System"),
        "encyclopediaStars": gettext("Stars"),
        "encyclopediaGalaxies": gettext("Galaxies"),
        "encyclopediaBlackHoles": gettext("Black Holes"),
        "encyclopediaNebulae": gettext("Nebulae"),
        "encyclopediaMoons": gettext("Moons"),
        "encyclopediaAsteroids": gettext("Asteroids"),
        "encyclopediaComets": gettext("Comets"),
        "encyclopediaExoplanets": gettext("Exoplanets"),
        "encyclopediaSpaceExploration": gettext("Space Exploration"),

        # Encyclopedia article content.
        "articleSunTitle": gettext("The Sun"),
        "articleSunSummary": gettext(
            "A G-type main-sequence star whose fusion powers the Solar System and defines our unit of planetary distance."
        ),
        "articleSolarSystemTitle": gettext("The Solar System"),
        "articleSolarSystemSummary": gettext(
            "The Sun, eight planets, their moons and smaller bodies bound together by gravity about 4.6 billion years ago."
        ),
        "articleSolarSystemFact": gettext(
            "The four inner planets are rocky; the four outer planets are giants of gas and ice."
        ),
        "articleSiriusTitle": gettext("Sirius"),
        "articleSiriusSummary": gettext(
            "The brightest star in Earth's night sky is a binary system about 8.6 light-years away."
        ),
        "articleSiriusFact": gettext(
            "Its white-dwarf companion was the first white dwarf ever discovered."
        ),
        "articleStarLifeTitle": gettext("The Life of a Star"),
        "articleStarLifeSummary": gettext(
            "Stars are born in gas clouds, burn hydrogen for most of their lives and end as dwarfs, neutron stars or black holes."
        ),
        "articleStarLifeFact": gettext(
            "A star's mass determines its lifespan: massive stars burn quickly, while small red dwarfs can last trillions of years."
        ),
        "articleMilkyWayTitle": gettext("The Milky Way"),
        "articleMilkyWaySummary": gettext(
            "Our barred spiral galaxy contains hundreds of billions of stars and a supermassive black hole at its centre."
        ),
        "articleMilkyWayFact": gettext(
            "The Sun completes one orbit around the galactic centre roughly every 230 million years."
        ),
        "articleAndromedaTitle": gettext("Andromeda Galaxy"),
        "articleAndromedaSummary": gettext(
            "The nearest large spiral galaxy lies about 2.5 million light-years away and is approaching the Milky Way."
        ),
        "articleAndromedaFact": gettext(
            "Andromeda is visible to the unaided eye from a dark sky and contains roughly one trillion stars."
        ),
        "articleSagittariusATitle": gettext("Sagittarius A*"),
        "articleSagittariusASummary": gettext(
            "The supermassive black hole at the centre of the Milky Way has a mass of about four million Suns."
        ),
        "articleSagittariusAFact": gettext(
            "Stars near Sagittarius A* orbit at extraordinary speeds, revealing the black hole's mass."
        ),
        "articleBlackHolesTitle": gettext("Black Holes"),
        "articleBlackHolesSummary": gettext(
            "Regions where gravity is so strong that nothing can escape once it crosses the event horizon."
        ),
        "articleBlackHolesFact": gettext(
            "Black holes are not cosmic vacuum cleaners; from a distance their gravity behaves like any other mass."
        ),
        "articleOrionTitle": gettext("Orion Nebula"),
        "articleOrionSummary": gettext(
            "A bright star-forming region about 1,300 light-years away, visible as a fuzzy patch in Orion's sword."
        ),
        "articleOrionFact": gettext(
            "The Trapezium cluster at its centre illuminates the surrounding gas and dust."
        ),
        "articleCrabTitle": gettext("Crab Nebula"),
        "articleCrabSummary": gettext(
            "The expanding wreckage of a supernova recorded by astronomers in the year 1054."
        ),
        "articleCrabFact": gettext(
            "A rapidly spinning neutron star at its centre powers the nebula's bright emission."
        ),
        "articleMoonTitle": gettext("Earth's Moon"),
        "articleMoonSummary": gettext(
            "Earth's only natural satellite, shaped by impacts and stabilising our planet's axial tilt."
        ),
        "articleMoonFact": gettext(
            "The Moon is drifting away from Earth at roughly 3.8 centimetres per year."
        ),
        "articleGanymedeTitle": gettext("Ganymede"),
        "articleGanymedeSummary": gettext(
            "Jupiter's largest moon and the largest moon in the Solar System, with a subsurface ocean."
        ),
        "articleGanymedeFact": gettext(
            "Ganymede is the only moon known to generate its own magnetic field."
        ),
        "articleAsteroidsTitle": gettext("Asteroids"),
        "articleAsteroidsSummary": gettext(
            "Rocky remnants of early planet formation, mostly orbiting between Mars and Jupiter."
        ),
        "articleAsteroidFact": gettext(
            "The largest asteroid, Ceres, is also classified as a dwarf planet."
        ),
        "articleCeresTitle": gettext("Ceres"),
        "articleCeresSummary": gettext(
            "A dwarf planet in the asteroid belt with a dusty icy surface and evidence of brines below it."
        ),
        "articleCeresFact": gettext(
            "Dawn was the first spacecraft to orbit two different worlds beyond Earth: Vesta and Ceres."
        ),
        "articleHalleyTitle": gettext("Halley's Comet"),
        "articleHalleySummary": gettext(
            "A famous short-period comet that returns to the inner Solar System about every 76 years."
        ),
        "articleHalleyFact": gettext(
            "Edmund Halley predicted its return in 1758; it was the first comet recognised as periodic."
        ),
        "articleCometsTitle": gettext("Comets"),
        "articleCometsSummary": gettext(
            "Icy small bodies that develop glowing comas and tails when warmed by the Sun."
        ),
        "articleCometFact": gettext(
            "A comet's tail always points roughly away from the Sun, not behind its path of travel."
        ),
        "articleTrappistTitle": gettext("TRAPPIST-1"),
        "articleTrappistSummary": gettext(
            "An ultra-cool dwarf star about 40 light-years away with seven Earth-sized planets."
        ),
        "articleTrappistFact": gettext(
            "Several TRAPPIST-1 planets lie in the star's habitable zone and are targets for atmosphere studies."
        ),
        "articleKeplerTitle": gettext("Kepler-186f"),
        "articleKeplerSummary": gettext(
            "An Earth-sized exoplanet orbiting a red dwarf about 580 light-years from Earth."
        ),
        "articleKeplerFact": gettext(
            "It was the first Earth-sized planet confirmed in the habitable zone of another star."
        ),
        "articleApollo11Title": gettext("Apollo 11"),
        "articleApollo11Summary": gettext(
            "The 1969 mission that landed the first humans on the Moon and returned scientific samples."
        ),
        "articleWebbTitle": gettext("James Webb Space Telescope"),
        "articleWebbSummary": gettext(
            "An infrared space observatory studying the first galaxies, star birth and exoplanet atmospheres."
        ),

        # Galaxy Explorer.
        "galaxyTitle": gettext("Galaxy Explorer"),
        "galaxySubtitle": gettext(
            "A logarithmic distance map of our neighbourhood and the wider universe."
        ),
        "galaxyMapLabel": gettext("Interactive deep-space distance map"),
        "galaxyEarth": gettext("Earth"),
        "galaxyCenterNote": gettext(
            "We are inside the Milky Way; its centre lies about 26,000 light-years away."
        ),
        "galaxyDistanceUnit": gettext("light-years"),
        "galaxyDistanceRings": gettext("DISTANCE RINGS"),
        "galaxyFilterAll": gettext("All objects"),
        "galaxyCategoryGalaxy": gettext("Galaxies"),
        "galaxyCategoryStar": gettext("Famous stars"),
        "galaxyCategoryNebula": gettext("Nebulae"),
        "galaxyCategoryExoplanet": gettext("Exoplanets"),
        "galaxyCategoryBlackHole": gettext("Black holes"),
        "galaxyCategoryDeepSpace": gettext("Deep space"),
        "galaxyDetails": gettext("OBJECT PROFILE"),
        "galaxyDistance": gettext("DISTANCE FROM EARTH"),
        "galaxyType": gettext("TYPE"),
        "galaxySource": gettext("Scientific source"),
        "galaxyEmpty": gettext("No objects in this category."),
        "galaxyStudied": gettext("Mark as studied"),
        "galaxySignInRequired": gettext("Sign in to save deep-space discoveries."),
        "galaxyQuality": gettext("Render quality"),
        "galaxyQualityAuto": gettext("Auto"),
        "galaxyQualityBalanced": gettext("Balanced"),
        "galaxyQualityEco": gettext("Eco"),
        "galaxyResetView": gettext("Reset view"),
        "galaxy3dNote": gettext(
            "Interactive 3D schematic — distances use a logarithmic scale; object sizes are symbolic."
        ),
        "galaxyWebGLFallback": gettext(
            "3D rendering is unavailable; showing the accessible 2D distance map."
        ),
        "galaxyMilkyWaySummary": gettext(
            "Our barred spiral galaxy: a disc of stars, gas and dust surrounding a central bar and black hole."
        ),
        "galaxyAndromedaSummary": gettext(
            "A large spiral galaxy on a collision course with the Milky Way in roughly four billion years."
        ),
        "galaxySiriusSummary": gettext(
            "A brilliant binary star system only 8.6 light-years from Earth."
        ),
        "galaxyVegaSummary": gettext(
            "A fast-rotating A-type star in Lyra that once served as the pole star."
        ),
        "galaxyBetelgeuseSummary": gettext(
            "A red supergiant in Orion whose changing brightness reveals unstable outer layers."
        ),
        "galaxyOrionSummary": gettext(
            "A nearby stellar nursery where new stars and protoplanetary discs are forming."
        ),
        "galaxyCrabSummary": gettext(
            "The remains of a supernova whose central neutron star pulses across the electromagnetic spectrum."
        ),
        "galaxyProximaSummary": gettext(
            "The nearest known exoplanet to Earth, orbiting the red dwarf Proxima Centauri."
        ),
        "galaxyTrappistSummary": gettext(
            "Seven Earth-sized worlds orbiting a cool dwarf star, several of them in the habitable zone."
        ),
        "galaxyKeplerSummary": gettext(
            "An Earth-sized rocky planet receiving starlight similar in intensity to Mars."
        ),
        "galaxySagittariusSummary": gettext(
            "The supermassive black hole at the centre of our galaxy, about four million solar masses."
        ),
        "galaxyCygnusSummary": gettext(
            "One of the first confirmed black-hole candidates, pulling matter from a companion star."
        ),
        "galaxySombreroSummary": gettext(
            "A giant elliptical and spiral galaxy 31 million light-years away with a prominent dust lane."
        ),

        # Learning Analytics.
        "analyticsTitle": gettext("Learning Analytics"),
        "analyticsSubtitle": gettext(
            "Charts are built only from your saved NOVA records."
        ),
        "analyticsWeeklyActivity": gettext("Weekly activity"),
        "analyticsEvents": gettext("Learning events"),
        "analyticsQuizzes": gettext("Quiz attempts"),
        "analyticsTours": gettext("Tour completions"),
        "analyticsChallenges": gettext("Challenge completions"),
        "analyticsBestQuiz": gettext("Best quiz score"),
        "analyticsTopics": gettext("Topics studied"),
        "analyticsCompletedChallenges": gettext("Completed challenges"),
        "analyticsNoData": gettext(
            "No saved learning data yet. Complete a quiz or study an object to see your chart."
        ),
        "analyticsSignInRequired": gettext("Sign in to see your learning analytics."),

        # Shared feedback.
        "savedStudy": gettext("Saved as studied"),
        "savedBookmark": gettext("Saved to library"),
        "xpEarned": gettext("XP earned"),
        "alreadyDone": gettext("Already completed today"),
        "loadingShort": gettext("Loading…"),
        "noPermission": gettext("Sign in to continue."),
        "recordSaved": gettext("Saved"),
        "recordRemoved": gettext("Removed"),
        "actionFailed": gettext("That action could not be completed."),
        "invalidRequest": gettext("Please check the information and try again."),
    }
