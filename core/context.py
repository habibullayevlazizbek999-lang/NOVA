"""Context available to every template."""
from django.conf import settings
from django.urls import translate_url
from django.utils.translation import get_language, get_language_info, gettext, override

from ai_assistant.services import is_configured

from .world_content import js_strings as world_module_js_strings


# Hero module panel names. These are canvas-rendered, so they need to be passed
# to the client explicitly; the all-language map lets the panels redraw live
# when the language switches without waiting for a document reload.
HERO_MODULE_LABEL_KEYS = (
    "aiStudio",
    "englishAcademy",
    "world3d",
    "spaceHub",
    "projects",
)
HERO_MODULE_LABELS = (
    "AI STUDIO",
    "ENGLISH ACADEMY",
    "3D WORLD",
    "SPACE HUB",
    "PROJECTS",
)


def _hero_module_strings():
    current = get_language() or settings.LANGUAGE_CODE
    all_languages = {}
    for code, _label in settings.LANGUAGES:
        with override(code):
            all_languages[code] = {
                key: gettext(label)
                for key, label in zip(HERO_MODULE_LABEL_KEYS, HERO_MODULE_LABELS)
            }
    return {
        "active": all_languages.get(current, all_languages.get(settings.LANGUAGE_CODE, {})),
        "all": all_languages,
    }


def _absolute_url(request, path):
    """Return a canonical absolute URL, honouring an optional SITE_URL."""
    base = (settings.SITE_URL or f"{request.scheme}://{request.get_host()}").rstrip("/")
    return f"{base}{path}"


def _js_strings():
    """Strings consumed by page scripts, translated with the active language."""
    strings = {
        "couldNotCreate": gettext("Could not create conversation."),
        "networkCreate": gettext("Network error while creating a conversation."),
        "confirmDelete": gettext("Delete this conversation permanently?"),
        "couldNotDelete": gettext("Could not delete that conversation."),
        "networkDelete": gettext("Network error while deleting."),
        "networkMessage": gettext("Network error — your message was not sent."),
        "appreciationError": gettext("Could not update appreciation. Please try again."),
        "confirmDeleteProject": gettext("Delete this project permanently?"),
        "liked": gettext("Liked"),
        "appreciate": gettext("Appreciate"),
        "requestFailed": gettext("The request failed."),
        "sessionExpired": gettext("Session expired. Please sign in again."),
        "invalidResponse": gettext("Invalid response from the server."),
        "newConversation": gettext("New conversation"),
        "renameConversation": gettext("Rename conversation"),
        "deleteConversation": gettext("Delete conversation"),
        "couldNotRename": gettext("Could not rename that conversation."),
        "noConversations": gettext("No conversations yet. Start one below."),
        "suggestExplain": gettext("Explain a concept simply"),
        "suggestPlan": gettext("Help me plan a project"),
        "suggestCritique": gettext("Critique my approach"),
        "beginThought": gettext("Begin a thought."),
        "beginThoughtText": gettext(
            "Ask a question, explore an idea or bring a problem. Your conversation is saved to your account."
        ),
        "tryDemo": gettext("Try demo"),
        "exitDemo": gettext("Exit demo"),
        "demoMode": gettext("Demo mode"),
        "standby": gettext("Standby"),
        "connected": gettext("Connected"),
        "demoBadge": gettext("DEMO · NOT AI"),
        "demoUnsavedBadge": gettext("DEMO · NOT SAVED"),
        "notSaved": gettext("Not saved — your message was not sent."),
        "demoActiveHint": gettext(
            "Demo mode is on. Replies are scripted locally and are never saved as AI responses."
        ),
        "realComposerHint": gettext(
            "Enter to send · Shift + Enter for a new line · Messages are sent to your configured provider"
        ),
        "demoComposerHint": gettext(
            "Enter to send · Shift + Enter for a new line · Demo replies are scripted locally and are never saved as AI responses"
        ),
        "demoExplain": gettext(
            "Demo reply — I would define the idea in one sentence, give a concrete example, then connect it to something you already know. This is a scripted example, not an AI-generated answer."
        ),
        "demoPlan": gettext(
            "Demo reply — Start with the outcome, list three milestones, then choose the smallest first step you can finish today. This is a scripted example, not an AI-generated answer."
        ),
        "demoCritique": gettext(
            "Demo reply — Check the goal, the evidence and the weakest assumption. Then change one thing and measure the result. This is a scripted example, not an AI-generated answer."
        ),
        "demoGeneric": gettext(
            "Demo reply — NOVA would clarify the goal, outline two or three options and suggest a next step. This is a scripted example, not an AI-generated answer."
        ),
        "desktop": gettext("Desktop"),
        "touch": gettext("Touch"),
        "ecoOn": gettext("Eco mode: on"),
        "ecoOff": gettext("Eco mode: off"),
        "nexus": gettext("Nexus"),
        "orbit": gettext("Orbit"),
        "field": gettext("Particle Field"),
        "fieldShort": gettext("Particle"),
        "qualityHigh": gettext("High"),
        "qualityBalanced": gettext("Balanced"),
        "qualityEco": gettext("Eco"),
        "pause": gettext("Pause"),
        "resume": gettext("Resume"),
        "rotateObject": gettext("Rotate object"),
        "stopRotation": gettext("Stop rotation"),
        "gravityOff": gettext("Gravity: off"),
        "gravityOn": gettext("Gravity: on"),
        "bloomOn": gettext("Bloom: on"),
        "bloomOff": gettext("Bloom: off"),
        "worldInspectHint": gettext(
            "Hover over an object to reveal its story. Click to focus your view on it."
        ),
        "worldNexusTier": gettext("CORE ARTIFACT"),
        "worldNexusTitle": gettext("The Nexus"),
        "worldNexusDescription": gettext(
            "A living lattice at the centre of the world. Its geometry reorganises as you move around it."
        ),
        "worldPrismTier": gettext("REFRACTION"),
        "worldPrismTitle": gettext("Prism Nine"),
        "worldPrismDescription": gettext(
            "An octahedral lens that splits light into the platform's three signature frequencies."
        ),
        "worldKnotTier": gettext("CONTINUUM"),
        "worldKnotTitle": gettext("Endless Loop"),
        "worldKnotDescription": gettext(
            "A torus knot with no beginning or end — a study in continuous systems and recursive thinking."
        ),
        "worldBeaconTier": gettext("SIGNAL"),
        "worldBeaconTitle": gettext("Beacon Twelve"),
        "worldBeaconDescription": gettext(
            "A dodecahedral transmitter broadcasting quietly to everything else in the field."
        ),
        "worldShardTier": gettext("FRAGMENT"),
        "worldShardTitle": gettext("Origin Shard"),
        "worldShardDescription": gettext(
            "The first object rendered in NOVA. Kept here as a reminder of where the world began."
        ),
        # Solar-system World strings.
        "labelsOn": gettext("Labels: on"),
        "labelsOff": gettext("Labels: off"),
        "orbitPathsOn": gettext("Orbit paths: on"),
        "orbitPathsOff": gettext("Orbit paths: off"),
        "bloomUnavailable": gettext("Bloom: unavailable"),
        "bloomUnavailableHint": gettext("Post-processing is unavailable on this device"),
        "orbitView": gettext("Orbit View"),
        "starField": gettext("Star Field"),
        "worldPlanetTier": gettext("CELESTIAL BODY"),
        "planetSun": gettext("Sun"),
        "tierStar": gettext("STAR"),
        "sunDescription": gettext(
            "The Sun is the star at the centre of the Solar System. Its gravity holds the planets in orbit and its light powers Earth's climate and life."
        ),
        "sunType": gettext("Star"),
        "sunDiameter": gettext("1,392,700 km"),
        "sunMass": gettext("1.989 × 10³⁰ kg"),
        "sunGravity": gettext("274 m/s²"),
        "sunPhotosphere": gettext("approximately 5,500°C"),
        "sunCore": gettext("approximately 15 million°C"),
        "sunAge": gettext("approximately 4.6 billion years"),
        "sunComposition": gettext("mainly hydrogen and helium"),
        "sunLightTime": gettext("approximately 8 minutes 20 seconds"),
        "sunImportance": gettext(
            "The Sun supplies almost all of Earth's energy. It drives weather, ocean currents, photosynthesis and the temperature range that makes liquid water possible."
        ),
        "sunStructure": gettext(
            "From the centre outward: core, radiative zone, convective zone, photosphere, chromosphere and corona. The corona extends far into space and is much hotter than the visible surface."
        ),
        "sunEnergy": gettext(
            "In the core, hydrogen nuclei fuse into helium under extreme pressure and temperature. The mass difference is released as energy, which takes thousands of years to reach the photosphere and about 8 minutes 20 seconds to reach Earth as sunlight."
        ),
        "sunFacts": gettext(
            "The Sun contains about 99.86% of the Solar System's mass. Its magnetic field produces sunspots, solar flares and coronal mass ejections on a roughly 11-year cycle."
        ),
        "sunMissions": gettext("Parker Solar Probe · Solar Orbiter · SOHO · Yohkoh · Ulysses"),
        "sunFact": gettext(
            "Light leaving the Sun reaches Earth in about 8 minutes 20 seconds, while energy made in the core can take tens of thousands of years to work outward."
        ),
        "planetInspectHint": gettext(
            "Click a planet to reveal its scientific profile. Drag to orbit the camera."
        ),
        "tierRocky": gettext("ROCKY PLANET"),
        "tierGas": gettext("GAS GIANT"),
        "tierIce": gettext("ICE GIANT"),
        "planetMercury": gettext("Mercury"),
        "planetVenus": gettext("Venus"),
        "planetEarth": gettext("Earth"),
        "planetMars": gettext("Mars"),
        "planetJupiter": gettext("Jupiter"),
        "planetSaturn": gettext("Saturn"),
        "planetUranus": gettext("Uranus"),
        "planetNeptune": gettext("Neptune"),
        "planetMercuryDescription": gettext(
            "The smallest planet and the closest to the Sun, with a cratered surface and almost no atmosphere."
        ),
        "planetVenusDescription": gettext(
            "A rocky world wrapped in dense clouds, where extreme greenhouse warming makes it the hottest planet."
        ),
        "planetEarthDescription": gettext(
            "Our ocean world: the only known planet with liquid surface water and life. A thin nitrogen-oxygen atmosphere and a magnetic field help sustain it."
        ),
        "planetMarsDescription": gettext(
            "The red planet, home to ancient riverbeds, polar ice and the tallest volcano in the solar system."
        ),
        "planetJupiterDescription": gettext(
            "The largest planet, a gas giant with banded clouds and the Great Red Spot, a storm larger than Earth."
        ),
        "planetSaturnDescription": gettext(
            "A gas giant renowned for its bright ring system of ice and rock particles."
        ),
        "planetUranusDescription": gettext(
            "An ice giant that rotates on its side, giving it extreme seasons and a pale cyan atmosphere."
        ),
        "planetNeptuneDescription": gettext(
            "The most distant planet, a deep-blue ice giant with the fastest winds measured in the solar system."
        ),
        # Expanded planetary profiles and satellite systems.
        "earthMassUnit": gettext("M⊕"),
        "metresPerSecondSquared": gettext("m/s²"),
        "hoursShort": gettext("h"),
        "factMercuryComposition": gettext(
            "Iron-rich core beneath a silicate mantle and cratered crust"
        ),
        "factMercuryMoons": gettext("None"),
        "factMercuryExploration": gettext("Mariner 10 · MESSENGER · BepiColombo"),
        "factMercuryDiscovery": gettext("Known since antiquity"),
        "factMercuryHighlight": gettext(
            "A day on Mercury (sunrise to sunrise) lasts about 176 Earth days — twice its year."
        ),
        "factVenusComposition": gettext(
            "Carbon dioxide atmosphere over basaltic crust, with sulphuric-acid clouds"
        ),
        "factVenusMoons": gettext("None"),
        "factVenusExploration": gettext("Venera 7 · Magellan · Akatsuki"),
        "factVenusDiscovery": gettext("Known since antiquity"),
        "factVenusHighlight": gettext(
            "Venus spins backwards so slowly that its day is longer than its year."
        ),
        "factEarthComposition": gettext(
            "Nitrogen-oxygen atmosphere, silicate mantle and liquid-water oceans"
        ),
        "factEarthMoons": gettext("Moon"),
        "factEarthExploration": gettext(
            "Continuous observation from orbit and the surface"
        ),
        "factEarthDiscovery": gettext("Known since antiquity"),
        "factEarthHighlight": gettext(
            "Liquid water covers about 71% of Earth's surface and its magnetic field deflects the solar wind."
        ),
        "factMarsComposition": gettext(
            "Thin carbon dioxide atmosphere over iron-oxide-rich basaltic crust"
        ),
        "factMarsMoons": gettext("Phobos, Deimos"),
        "factMarsExploration": gettext("Viking 1 · Curiosity · Perseverance"),
        "factMarsDiscovery": gettext("Known since antiquity"),
        "factMarsHighlight": gettext(
            "Olympus Mons rises about 22 km, nearly three times the height of Everest."
        ),
        "factJupiterComposition": gettext(
            "Hydrogen and helium around a dense core; ammonia cloud bands"
        ),
        "factJupiterMoons": gettext("Io, Europa, Ganymede, Callisto (Galilean moons)"),
        "factJupiterExploration": gettext("Voyager 1 · Galileo · Juno · Europa Clipper"),
        "factJupiterDiscovery": gettext(
            "Known since antiquity · Galilean moons discovered in 1610"
        ),
        "factJupiterHighlight": gettext(
            "The Great Red Spot is a storm that has been observed for centuries."
        ),
        "factSaturnComposition": gettext(
            "Hydrogen and helium with ammonia clouds and water-ice rings"
        ),
        "factSaturnMoons": gettext("Titan, Enceladus, Rhea, Iapetus"),
        "factSaturnExploration": gettext("Voyager 2 · Cassini–Huygens"),
        "factSaturnDiscovery": gettext(
            "Known since antiquity · rings observed by Galileo in 1610"
        ),
        "factSaturnHighlight": gettext(
            "Saturn's average density is lower than water; its rings span hundreds of thousands of kilometres."
        ),
        "factUranusComposition": gettext(
            "Hydrogen, helium and methane around a water-ammonia icy interior"
        ),
        "factUranusMoons": gettext("Miranda, Ariel, Umbriel, Titania, Oberon"),
        "factUranusExploration": gettext("Voyager 2 (flyby)"),
        "factUranusDiscovery": gettext("Discovered by William Herschel in 1781"),
        "factUranusHighlight": gettext(
            "Its 98° tilt means each pole gets about 42 years of continuous sunlight and darkness."
        ),
        "factNeptuneComposition": gettext(
            "Hydrogen, helium and methane with a hot, dense icy interior"
        ),
        "factNeptuneMoons": gettext("Triton, Nereid"),
        "factNeptuneExploration": gettext("Voyager 2 (flyby)"),
        "factNeptuneDiscovery": gettext(
            "Predicted mathematically, discovered in 1846"
        ),
        "factNeptuneHighlight": gettext(
            "Winds on Neptune can exceed 2,000 km/h, the fastest in the solar system."
        ),
        "kilometresShort": gettext("km"),
        "millionKm": gettext("million km"),
        "billionKm": gettext("billion km"),
        "days": gettext("days"),
        "years": gettext("years"),
        "au": gettext("AU"),
        "degreesC": gettext("°C"),
        # NOVA English Academy strings consumed by static/js/english.js.
        "englishAnswerSaved": gettext("Answer saved."),
        "englishCorrect": gettext("Correct!"),
        "englishIncorrect": gettext("Not quite."),
        "englishTryAgain": gettext("Try again."),
        "englishNoAnswer": gettext("Select an answer before checking."),
        "englishNetworkError": gettext("Network error. Please try again."),
        "englishRequestFailed": gettext("Could not save your answer. Please try again."),
        "englishInvalidResponse": gettext("Invalid response from the server."),
        "englishPlay": gettext("Play audio"),
        "englishStop": gettext("Stop audio"),
        "englishTranscriptShow": gettext("Show transcript"),
        "englishTranscriptHide": gettext("Hide transcript"),
        "englishFlip": gettext("Flip card"),
        "englishRemembered": gettext("I remembered it"),
        "englishPracticeAgain": gettext("I need more practice"),
        "englishSelfSaved": gettext("Self-assessment saved."),
        "englishChooseScore": gettext("Choose a score from 1 to 5."),
        "englishWriteResponse": gettext("Write your response before saving."),
        "englishResponseSaved": gettext("Your response was saved."),
        "englishTaskSaved": gettext("Task saved."),
    }
    strings.update(world_module_js_strings())
    hero_modules = _hero_module_strings()
    strings["heroModules"] = hero_modules["active"]
    strings["heroModulesAll"] = hero_modules["all"]
    return strings


def nova_context(request):
    return {
        "site_name": "NOVA",
        "site_tagline": gettext("Intelligence, rendered."),
        "ai_configured": is_configured(),
    }


def language_context(request):
    current = get_language() or settings.LANGUAGE_CODE
    path = request.get_full_path()
    languages = []
    for code, _label in settings.LANGUAGES:
        info = get_language_info(code)
        relative_url = translate_url(path, code)
        languages.append(
            {
                "code": code,
                "name": info["name_local"],
                "url": relative_url,
                "absolute_url": _absolute_url(request, relative_url),
            }
        )
    alternates = {item["code"]: item["url"] for item in languages}
    return {
        "LANGUAGES": languages,
        "current_language": current,
        "language_prefix": "" if current == settings.LANGUAGE_CODE else f"/{current}",
        "alternate_urls": alternates,
        "absolute_alternate_urls": {
            code: _absolute_url(request, url) for code, url in alternates.items()
        },
        "canonical_url": _absolute_url(request, request.path),
        "og_image_url": _absolute_url(
            request, f"{settings.STATIC_URL}images/nova-mark.svg"
        ),
        "i18n_strings": _js_strings(),
    }
