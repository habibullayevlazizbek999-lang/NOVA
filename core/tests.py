import json
import re
from pathlib import Path

from django.conf import settings
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from accounts.models import User
from projects.models import Category, Project

from .world_content import QUIZ_QUESTIONS, public_payload, quiz_answer_map


class PublicPageTests(TestCase):
    def test_public_pages_render(self):
        for name in [
            "core:home", "core:world", "projects:list", "achievements:leaderboard",
            "accounts:login", "accounts:register", "api:root", "api:stats",
        ]:
            with self.subTest(name=name):
                response = self.client.get(reverse(name))
                self.assertEqual(response.status_code, 200)

    def test_unknown_page_returns_404(self):
        self.assertEqual(self.client.get("/definitely-not-a-page/").status_code, 404)

    def test_robots_and_sitemap(self):
        self.assertEqual(self.client.get("/robots.txt").status_code, 200)
        self.assertEqual(self.client.get("/sitemap.xml").status_code, 200)


class OperationsAndSeoTests(TestCase):
    def test_health_is_language_neutral_and_database_free(self):
        for path in ("/health", "/health/"):
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertEqual(response.status_code, 200)
                self.assertEqual(response.json(), {"status": "ok"})

    def test_robots_advertises_sitemap_and_localised_private_routes(self):
        body = self.client.get("/robots.txt").content.decode("utf-8")
        self.assertIn("Sitemap: http://testserver/sitemap.xml", body)
        for rule in (
            "Disallow: /admin/",
            "Disallow: /media/",
            "Disallow: /dashboard/",
            "Disallow: /uz/dashboard/",
            "Disallow: /ru/studio/",
        ):
            with self.subTest(rule=rule):
                self.assertIn(rule, body)

    def test_sitemap_includes_published_projects_with_lastmod(self):
        owner = User.objects.create_user("seoowner", "seo@example.com", "Password!1234")
        category = Category.objects.create(name="SEO", slug="seo")
        Project.objects.create(
            title="Sitemap Example",
            slug="sitemap-example",
            summary="Verified sitemap coverage.",
            description="A published project with a real timestamp.",
            category=category,
            owner=owner,
            status=Project.Status.PUBLISHED,
            published_at=timezone.now(),
        )
        body = self.client.get("/sitemap.xml").content.decode("utf-8")
        self.assertIn("<lastmod>", body)
        for loc in (
            "http://testserver/projects/sitemap-example/",
            "http://testserver/uz/projects/sitemap-example/",
            "http://testserver/ru/projects/sitemap-example/",
        ):
            with self.subTest(loc=loc):
                self.assertIn(loc, body)

    def test_pages_expose_canonical_and_open_graph_metadata(self):
        for path in ("/", "/uz/space/"):
            with self.subTest(path=path):
                html = self.client.get(path).content.decode("utf-8")
                self.assertIn(f'<link rel="canonical" href="http://testserver{path}">', html)
                self.assertIn('property="og:type" content="website"', html)
                self.assertIn('property="og:title"', html)
                self.assertIn('property="og:image"', html)


class WorldPageTests(TestCase):
    def test_world_exposes_detailed_profile_fields(self):
        html = self.client.get(reverse("core:world")).content.decode("utf-8")
        expected_ids = [
            "worldCanvas", "worldFallback", "worldInfo", "infoTier", "infoTitle",
            "infoDescription", "infoDiameter", "infoDistance", "infoPeriod",
            "infoMoons", "infoTemperature", "infoMass", "infoGravity", "infoDay",
            "infoTilt", "infoComposition", "infoMoonsDetail", "infoExploration",
            "infoDiscovery", "infoFact", "sunInfo", "sunTier", "sunTitle",
            "sunDescription", "sunType", "sunDiameter", "sunMass", "sunGravity",
            "sunPhotosphere", "sunCore", "sunAge", "sunComposition",
            "sunLightTime", "sunImportance", "sunStructure", "sunEnergy",
            "sunFacts", "sunMissions", "sunFact", "worldPlanet", "worldFocus",
            "worldLabelsToggle", "worldSpeed", "worldSpeedValue"
        ]
        for element_id in expected_ids:
            with self.subTest(element_id=element_id):
                self.assertIn(f'id="{element_id}"', html)
        self.assertIn('data-scene="nexus"', html)
        self.assertIn('data-scene="orbit"', html)
        self.assertIn('data-scene="field"', html)

    def test_sun_has_a_separate_information_panel(self):
        html = self.client.get(reverse("core:world")).content.decode("utf-8")
        self.assertRegex(html, r'id="sunInfo"[^>]*\bhidden\b')
        for text in (
            "SUN INFORMATION", "Photosphere temperature", "Core temperature",
            "Light travel time to Earth", "Energy generation", "Space missions",
        ):
            with self.subTest(text=text):
                self.assertIn(text, html)

    def test_sun_is_selectable_without_becoming_a_ninth_planet(self):
        html = self.client.get(reverse("core:world")).content.decode("utf-8")
        values = re.findall(r'<option value="([^"]+)">', html)
        self.assertEqual(values.count("sun"), 1)
        for planet in (
            "mercury", "venus", "earth", "mars", "jupiter",
            "saturn", "uranus", "neptune",
        ):
            with self.subTest(planet=planet):
                self.assertEqual(values.count(planet), 1)

        script = (Path(settings.BASE_DIR) / "static/js/three-world.js").read_text(
            encoding="utf-8"
        )
        self.assertIn("const SUN_INDEX = -2;", script)
        self.assertIn("function selectSun(focus) {", script)
        planet_data = script.split("const bodyData = [", 1)[1].split("\n  ];", 1)[0]
        self.assertEqual(len(re.findall(r'\bid: "', planet_data)), 8)
        self.assertNotIn('id: "sun"', planet_data)


class WorldScienceDeckTests(TestCase):
    """Regression coverage for the five new World modules."""

    def test_science_deck_markup_is_present(self):
        html = self.client.get(reverse("core:world")).content.decode("utf-8")
        for element_id in (
            "spaceHub", "hubStatus", "hubError", "compareChoices", "compareChart",
            "missionGrid", "missionSearch", "explorerCanvas", "explorerPlanet",
            "quizDifficulties", "quizHistory", "tourStops", "tourContent",
            "nova-space-content",
        ):
            with self.subTest(element_id=element_id):
                self.assertIn(f'id="{element_id}"', html)
        for module in ("compare", "missions", "explorer", "quiz", "tours"):
            with self.subTest(module=module):
                self.assertIn(f'data-module="{module}"', html)
                self.assertIn(f'data-module-panel="{module}"', html)
        self.assertIn('data-authenticated="false"', html)
        self.assertIn("world-modules.js?v=20261206e", html)

    def test_public_content_is_scientifically_structured(self):
        payload = public_payload()
        self.assertEqual(len(payload["comparison"]), 9)
        self.assertEqual(
            [body["id"] for body in payload["comparison"]],
            [
                "sun", "mercury", "venus", "earth", "mars",
                "jupiter", "saturn", "uranus", "neptune",
            ],
        )
        self.assertEqual(len(payload["explorerPlanets"]), 8)
        self.assertEqual(len(payload["missions"]), 13)
        self.assertEqual(len(payload["tourStops"]), 9)
        self.assertIn("solar-orbiter", [m["id"] for m in payload["missions"]])
        self.assertTrue(all(m["source"].startswith("https://") for m in payload["missions"]))
        self.assertTrue(all("nasa.gov" in m["source"] for m in payload["missions"]))
        self.assertTrue(all(m.get("historyKey") and m.get("visual") for m in payload["missions"]))
        self.assertEqual(len(payload["encyclopediaCategories"]), 10)
        self.assertEqual(len(payload["encyclopediaArticles"]), 20)
        self.assertEqual(len(payload["galaxyObjects"]), 13)
        self.assertEqual(len(payload["dailyChallenges"]), 5)

        self.assertEqual(sum(len(items) for items in QUIZ_QUESTIONS.values()), 18)
        answer_map = quiz_answer_map()
        self.assertEqual(len(answer_map), 18)
        for questions in QUIZ_QUESTIONS.values():
            for question in questions:
                option_ids = {option["id"] for option in question["options"]}
                self.assertEqual(len(option_ids), 4)
                self.assertIn(question["correct"], option_ids)
                self.assertEqual(answer_map[question["id"]], question["correct"])
        self.assertNotIn("answerMap", payload)

    def test_explorer_cutaway_data_is_concentric(self):
        payload = public_payload()
        layers = payload["earthLayers"]
        self.assertEqual(
            [layer["id"] for layer in layers],
            ["earthInnerCore", "earthOuterCore", "earthMantle", "earthCrust"],
        )
        expected_boundaries = [(0, 0.30), (0.30, 0.85), (0.85, 1.50), (1.50, 1.56)]
        expected_colors = {
            "earthInnerCore": "#F2D36A",
            "earthOuterCore": "#D8741F",
            "earthMantle": "#8C3A28",
            "earthCrust": "#76675B",
        }
        self.assertEqual(len({color.upper() for color in expected_colors.values()}), 4)
        for layer, (inner, outer) in zip(layers, expected_boundaries):
            with self.subTest(layer=layer["id"]):
                self.assertAlmostEqual(layer["innerRadius"], inner)
                self.assertAlmostEqual(layer["outerRadius"], outer)
                self.assertLess(layer["innerRadius"], layer["outerRadius"])
                self.assertEqual(layer["color"].upper(), expected_colors[layer["id"]])
        self.assertEqual(payload["planetLayers"]["earth"], payload["earthLayers"])

        expected_ids = {
            "mercury": [
                "mercuryIronCore", "mercuryLiquidCore", "mercuryMantle", "mercuryCrust",
            ],
            "venus": ["venusCore", "venusMantle", "venusCrust"],
            "earth": ["earthInnerCore", "earthOuterCore", "earthMantle", "earthCrust"],
            "mars": ["marsCore", "marsMantle", "marsCrust"],
            "jupiter": [
                "jupiterCore", "jupiterMetallic", "jupiterMolecular", "jupiterClouds",
            ],
            "saturn": [
                "saturnCore", "saturnMetallic", "saturnMolecular", "saturnClouds",
            ],
            "uranus": [
                "uranusCore", "uranusMantle", "uranusEnvelope", "uranusAtmosphere",
            ],
            "neptune": [
                "neptuneCore", "neptuneMantle", "neptuneEnvelope", "neptuneAtmosphere",
            ],
        }
        self.assertEqual(set(payload["planetLayers"]), set(expected_ids))
        styles = {
            "solidCore", "liquidCore", "mantle", "crust",
            "ionicMantle", "gas", "clouds",
        }
        for planet, ids in expected_ids.items():
            with self.subTest(planet=planet):
                planet_layers = payload["planetLayers"][planet]
                self.assertEqual([layer["id"] for layer in planet_layers], ids)
                self.assertAlmostEqual(planet_layers[0]["innerRadius"], 0)
                self.assertAlmostEqual(planet_layers[-1]["outerRadius"], 1.56)
                boundary = 0
                colors = []
                for layer in planet_layers:
                    with self.subTest(planet=planet, layer=layer["id"]):
                        self.assertAlmostEqual(layer["innerRadius"], boundary)
                        self.assertLess(layer["innerRadius"], layer["outerRadius"])
                        self.assertLessEqual(layer["outerRadius"], 1.56)
                        self.assertTrue(layer["labelKey"])
                        self.assertTrue(layer["descKey"])
                        self.assertRegex(layer["color"], r"^#[0-9A-F]{6}$")
                        self.assertIn(layer["style"], styles)
                        self.assertIsInstance(layer["approximate"], bool)
                        colors.append(layer["color"].upper())
                        boundary = layer["outerRadius"]
                self.assertEqual(len(colors), len(set(colors)))

        expected_boundaries = {
            "mercury": [0, 0.66, 1.33, 1.54, 1.56],
            "saturn": [0, 0.36, 1.04, 1.50, 1.56],
            "uranus": [0, 0.52, 1.34, 1.51, 1.56],
            "neptune": [0, 0.60, 1.36, 1.51, 1.56],
        }
        planet_layers_by_id = payload["planetLayers"]
        for planet, boundaries in expected_boundaries.items():
            with self.subTest(planet=planet, context="planet-specific-boundaries"):
                planet_layers = planet_layers_by_id[planet]
                actual = [planet_layers[0]["innerRadius"]]
                actual.extend(layer["outerRadius"] for layer in planet_layers)
                for value, expected in zip(actual, boundaries):
                    self.assertAlmostEqual(value, expected)
        self.assertGreater(
            planet_layers_by_id["neptune"][0]["outerRadius"],
            planet_layers_by_id["uranus"][0]["outerRadius"],
        )
        self.assertNotEqual(
            [layer["outerRadius"] for layer in planet_layers_by_id["uranus"]],
            [layer["outerRadius"] for layer in planet_layers_by_id["neptune"]],
        )
        for body in payload["explorerPlanets"]:
            with self.subTest(planet=body["id"]):
                self.assertIsNotNone(body.get("distanceKm"))
                self.assertIn(body.get("distanceUnitKey"), ("millionKm", "billionKm"))
                self.assertIsNotNone(body.get("au"))

    def test_explorer_planet_models_are_scientifically_distinct(self):
        payload = public_payload()
        layers = payload["planetLayers"]
        self.assertNotEqual(
            [layer["id"] for layer in layers["mercury"]],
            [layer["id"] for layer in layers["mars"]],
        )
        self.assertNotEqual(
            [layer["id"] for layer in layers["venus"]],
            [layer["id"] for layer in layers["earth"]],
        )
        terrestrial = ("mercury", "venus", "earth", "mars")
        for planet in terrestrial:
            with self.subTest(planet=planet):
                self.assertTrue(
                    all(
                        layer["style"] in {"solidCore", "liquidCore", "mantle", "crust"}
                        for layer in layers[planet]
                    )
                )
        for planet in ("jupiter", "saturn"):
            with self.subTest(planet=planet):
                self.assertEqual(
                    [layer["style"] for layer in layers[planet]],
                    ["solidCore", "liquidCore", "gas", "clouds"],
                )
        for planet in ("uranus", "neptune"):
            with self.subTest(planet=planet):
                self.assertEqual(
                    [layer["style"] for layer in layers[planet]],
                    ["solidCore", "ionicMantle", "gas", "clouds"],
                )
        approximated = {
            planet for planet, items in layers.items()
            if any(layer["approximate"] for layer in items)
        }
        self.assertTrue({"mercury", "venus", "mars", "jupiter", "saturn", "uranus", "neptune"} <= approximated)
        self.assertNotIn("earth", approximated)

    def test_explorer_planets_reuse_distinct_planet_textures(self):
        payload = public_payload()
        planets = payload["explorerPlanets"]
        self.assertEqual(
            [body["id"] for body in planets],
            ["mercury", "venus", "earth", "mars", "jupiter", "saturn", "uranus", "neptune"],
        )
        self.assertEqual(len({body["texture"] for body in planets}), 8)
        for body in planets:
            with self.subTest(planet=body["id"]):
                visual = body["visual"]
                self.assertGreater(visual["bumpScale"], 0)
                self.assertGreater(visual["roughness"], 0)
                self.assertIn("coreColor", visual)
                self.assertIsInstance(visual["clouds"], bool)
                self.assertIsInstance(visual["rings"], bool)
        self.assertTrue(next(b for b in planets if b["id"] == "earth")["visual"]["clouds"])
        self.assertTrue(next(b for b in planets if b["id"] == "saturn")["visual"]["rings"])

    def test_explorer_uses_lit_pbr_interior_materials(self):
        script = (Path(settings.BASE_DIR) / "static/js/world-modules.js").read_text(
            encoding="utf-8"
        )
        self.assertIn("function asLinearColor(value)", script)
        self.assertIn("const color = asLinearColor(layer.color);", script)
        self.assertIn("const LAYER_MATERIALS = {", script)
        self.assertIn("function createInteriorMaterial(layer, isFace, isEarth)", script)
        self.assertIn("new THREE.MeshStandardMaterial({", script)
        self.assertIn("color,", script)
        self.assertIn("emissive: color.clone().multiplyScalar(0.32),", script)
        self.assertIn("emissiveIntensity: spec.emissive,", script)
        self.assertIn("roughness: spec.roughness,", script)
        self.assertIn("metalness: spec.metalness,", script)
        self.assertIn("material.userData.baseEmissiveIntensity = spec.emissive;", script)
        self.assertIn("material.userData.selected = false;", script)
        self.assertIn(
            "shader.uniforms.uNovaSelected = { value: material.userData.selected ? 1 : 0 };",
            script,
        )
        self.assertIn("shader.uniforms.uNovaMode = { value: style };", script)
        self.assertIn("shader.uniforms.uNovaInner = { value: layer.innerRadius };", script)
        self.assertIn("shader.uniforms.uNovaFace = { value: isFace ? 1 : 0 };", script)
        self.assertIn("shader.uniforms.uNovaEarth = { value: isEarth ? 1 : 0 };", script)
        self.assertIn("shader.uniforms.uNovaTime = { value: 0 };", script)
        self.assertIn("float novaFbm(vec3 p) {", script)
        self.assertIn("if (uNovaEarth > 0.5) {", script)
        self.assertIn("shader.uniforms.uNovaTime.value = performance.now() * 0.001;", script)
        self.assertIn("varying vec3 vNovaViewPosition;", script)
        self.assertIn("float nStrata = sin(vNovaLocal.y * 15.0", script)
        self.assertIn("float nIonic = sin(vNovaLocal.y * 10.0", script)
        self.assertIn("float nBelt = sin(vNovaLocal.y * 19.0", script)
        self.assertIn("float nWisp = smoothstep(0.08, 0.30", script)
        self.assertIn(
            "material.emissiveIntensity = material.userData.baseEmissiveIntensity * entry.glow;",
            script,
        )
        self.assertIn("material.userData.selected = selected;", script)
        self.assertIn("if (shader && shader.uniforms.uNovaSelected) {", script)
        self.assertIn("shader.uniforms.uNovaSelected.value = selected ? 1 : 0;", script)
        self.assertIn("diffuseColor.rgb *= 1.0 - nFresnel * 0.16;", script)
        self.assertIn("diffuseColor.rgb *= 1.0 - nSeam * 0.05;", script)
        self.assertIn('polygonOffset: isFace,', script)
        self.assertIn('polygonOffsetFactor: isFace ? -1 : 0,', script)
        self.assertIn("const SPHERE_HEIGHT_SEGMENTS = 64;", script)
        self.assertIn("const thetaSegments = SPHERE_HEIGHT_SEGMENTS;", script)
        self.assertIn(
            'geometry.setAttribute("normal", new THREE.Float32BufferAttribute(normals, 3));',
            script,
        )
        self.assertIn("const RIGHT_HALF_NORMAL = [1, 0, 0];", script)
        self.assertIn("const LEFT_HALF_NORMAL = [-1, 0, 0];", script)
        self.assertIn("const BACK_HALF_NORMAL = [0, 0, -1];", script)
        self.assertIn("const CUT_FACE_PHI = 0;", script)
        self.assertIn("material.userData.isFace = isFace;", script)
        self.assertIn(".replace(\"#include <emissivemap_fragment>\"", script)
        self.assertIn("float novaStrength = 0.80 + novaEdge * 0.95 + nBand * 0.18;", script)
        self.assertIn("totalEmissiveRadiance += novaTint * novaStrength;", script)
        self.assertIn("uNovaSelected * (0.38 + nAccent * 0.42)", script)
        self.assertIn("entry.targetGlow = selected ? 2.25 : 1;", script)
        self.assertIn("new THREE.DirectionalLight(0xbfe6ff, 0.32)", script)
        self.assertIn('const NO_INTERIOR_FILL_PLANETS = new Set(["uranus", "neptune"]);', script)
        self.assertIn(
            "state.interiorFill.visible = cutaway && !NO_INTERIOR_FILL_PLANETS.has(state.planet.id);",
            script,
        )
        self.assertNotIn("state.interiorFill.layers.set(", script)
        self.assertNotIn("state.camera.layers.enable(", script)
        self.assertIn('info.style.setProperty("--layer-color", layerColor)', script)
        self.assertIn("info.style.borderLeftColor = layerColor;", script)
        for stale in (
            "color: 0x000000,", "metalness: 1,", "toneMapped: false,",
            "createLayerFinishMaterial", "finishMaterials", "uSelected:",
            "asSrgbArray", "vLocalPosition",
        ):
            with self.subTest(stale=stale):
                self.assertNotIn(stale, script)

    def test_explorer_reuses_realistic_solar_system_material_setup(self):
        script = (Path(settings.BASE_DIR) / "static/js/world-modules.js").read_text(
            encoding="utf-8"
        )
        self.assertIn("function prepareTexture(texture, isColor)", script)
        self.assertIn("if (isColor && THREE.RepeatWrapping) texture.wrapS = THREE.RepeatWrapping;", script)
        self.assertIn("function createRingColorTexture()", script)
        self.assertIn("function resetSurfaceMaterials(planet, visual)", script)
        self.assertIn("function applyPlanetSurfaceTexture(texture, visual)", script)
        self.assertIn(
            "[state.surfaceMaterial, state.cutawaySurfaceMaterial, state.cutawaySurfaceBackMaterial]",
            script,
        )
        self.assertIn("material.bumpMap = texture;", script)
        self.assertIn("material.bumpScale = visual.bumpScale || 0.025;", script)
        self.assertIn("applyPlanetSurfaceTexture(texture, visual);", script)
        self.assertIn("function setMaterialClipping(material, planes)", script)
        self.assertIn(
            "state.cutSurfaceGeometry = new THREE.SphereGeometry(", script
        )
        self.assertIn(
            "state.cutCloudGeometry = new THREE.SphereGeometry(CUT_SURFACE_RADIUS + 0.01, 72, 48);",
            script,
        )
        self.assertNotIn("function remapCutSurfaceUvs(geometry)", script)
        self.assertIn("state.clouds.material.alphaMap = texture;", script)
        self.assertIn('textureUrl(visual.cloudTexture || "earth_clouds.jpg")', script)
        self.assertIn('textureUrl("saturn_ring_alpha.png")', script)
        self.assertIn("state.glow * state.atmosphereIntensity", script)
        self.assertIn("state.cutawaySurfaceMaterial.emissive.set(0x000000);", script)
        self.assertIn("function setLayerTargets(selectedId)", script)
        self.assertNotIn("const highlightOuterSurface =", script)
        self.assertNotIn("state.cutawaySurfaceMaterial.color.copy(color);", script)

    def test_explorer_every_planet_defaults_to_realistic_exterior(self):
        script = (Path(settings.BASE_DIR) / "static/js/world-modules.js").read_text(
            encoding="utf-8"
        )
        self.assertIn("const RIGHT_HALF_NORMAL = [1, 0, 0];", script)
        self.assertIn("const LEFT_HALF_NORMAL = [-1, 0, 0];", script)
        self.assertIn("const BACK_HALF_NORMAL = [0, 0, -1];", script)
        self.assertIn("const SURFACE_RADIUS = 1.55;", script)
        self.assertIn("const CUT_SURFACE_RADIUS = 1.565;", script)
        self.assertIn("CUT_SURFACE_RADIUS, SPHERE_WIDTH_SEGMENTS, SPHERE_HEIGHT_SEGMENTS", script)
        self.assertIn('const EARTH_SURFACE_LAYER_ID = "earthSurface";', script)
        self.assertIn("function surfaceLayerId(planet)", script)
        self.assertIn('return planet.id === "earth"', script)
        self.assertIn("content.planetLayers && content.planetLayers[planet.id]", script)
        self.assertIn("[surfaceLayerFor(state.planet), ...planetLayerList(state.planet)", script)
        self.assertIn("return state.layer !== surfaceLayerId(state.planet);", script)
        self.assertIn("surfaceMaterial: null, cutawaySurfaceMaterial: null", script)
        self.assertIn("state.cutawaySurfaceMaterial = new THREE.MeshStandardMaterial({", script)
        self.assertIn(
            "const material = cutaway ? state.cutawaySurfaceMaterial : state.surfaceMaterial;",
            script,
        )
        self.assertIn("if (state.surface.material !== material) state.surface.material = material;", script)
        self.assertIn("color: 0xffffff, emissive: 0x000000, emissiveIntensity: 0", script)
        self.assertIn("state.clouds.visible = Boolean(state.clouds.material.alphaMap);", script)
        self.assertIn("state.atmosphere.visible = Boolean(visual.atmosphereColor) && !cutaway;", script)
        self.assertIn("const rightClip = cutaway ? [state.rightHalfPlane] : [];", script)
        self.assertIn(
            "const shellClip = cutaway ? [state.leftHalfPlane, state.backHalfPlane] : [];",
            script,
        )
        self.assertIn("const faceClip = cutaway ? [state.leftHalfPlane] : [];", script)
        self.assertIn("setMaterialClipping(material, rightClip);", script)
        self.assertIn("setMaterialClipping(state.clouds.material, rightClip);", script)
        self.assertIn("setMaterialClipping(state.atmosphere.material, rightClip);", script)
        self.assertIn("setMaterialClipping(entry.shell.material, shellClip);", script)
        self.assertIn('face.userData.cutSide === "secondary" ? [] : faceClip', script)
        self.assertIn("state.surfaceBack.visible = cutaway;", script)
        self.assertIn("const backMaterial = cutaway", script)
        self.assertIn("state.renderer.localClippingEnabled = true;", script)
        self.assertIn("new THREE.Vector3(...RIGHT_HALF_NORMAL), 0", script)
        self.assertIn("new THREE.Vector3(...LEFT_HALF_NORMAL), 0", script)
        self.assertIn("new THREE.Vector3(...BACK_HALF_NORMAL), 0", script)
        self.assertIn("function updateCutPlanes()", script)
        self.assertIn("state.group.getWorldQuaternion(state.cutQuaternion)", script)
        self.assertIn(
            "state.rightHalfPlane.normal.set(...RIGHT_HALF_NORMAL).applyQuaternion(quaternion);",
            script,
        )
        self.assertIn(
            "state.leftHalfPlane.normal.set(...LEFT_HALF_NORMAL).applyQuaternion(quaternion);",
            script,
        )
        self.assertIn(
            "state.backHalfPlane.normal.set(...BACK_HALF_NORMAL).applyQuaternion(quaternion);",
            script,
        )
        self.assertNotIn("function alignInteriorCut()", script)
        self.assertNotIn(
            "state.interiorGroup.quaternion.copy(state.group.quaternion).invert();", script
        )
        self.assertNotIn("state.interiorGroup.quaternion", script)
        self.assertIn("updateCutPlanes();", script)
        self.assertIn("state.ringCutPlane = new THREE.Plane(", script)
        self.assertIn("state.rings.visible = hasRings;", script)
        self.assertIn("const hasRings = Boolean(visual.rings);", script)
        self.assertIn("ringMaterial.clippingPlanes = cutaway && hasRings && state.ringCutPlane", script)
        self.assertIn("state.ringCutPlane.normal", script)
        self.assertNotIn("state.rings.visible = Boolean(visual.rings) && !cutaway;", script)
        self.assertIn("function disposeInterior()", script)
        self.assertIn("function buildInterior(planet)", script)
        self.assertIn('const isEarth = planet.id === "earth";', script)
        self.assertIn(
            "state.interiorMeshes = layers.map(\n"
            "        (layer, index) => createInteriorLayer(layer, index, isEarth)\n"
            "      );",
            script,
        )
        self.assertIn("buildInterior(planet);", script)
        self.assertIn("setLayerTargets(cutaway ? state.layer : \"\");", script)
        self.assertRegex(
            script, r"(?s)function renderLayers\(\) \{.*?const layers = currentLayers\(\);"
        )
        self.assertIn("uNovaSelected * (0.38 + nAccent * 0.42)", script)
        for stale in (
            "state.earthCutawayMaterial", "state.genericCore", "state.genericFaces",
            "state.earthMeshes", "createEarthShell", "setEarthTargets",
        ):
            with self.subTest(stale=stale):
                self.assertNotIn(stale, script)

    def test_explorer_cross_section_uses_exact_world_space_halves(self):
        script = (Path(settings.BASE_DIR) / "static/js/world-modules.js").read_text(
            encoding="utf-8"
        )
        self.assertIn("const RIGHT_HALF_NORMAL = [1, 0, 0];", script)
        self.assertIn("const LEFT_HALF_NORMAL = [-1, 0, 0];", script)
        self.assertIn("const BACK_HALF_NORMAL = [0, 0, -1];", script)
        self.assertIn("const CUT_FACE_PHI = 0;", script)
        self.assertIn("rightHalfPlane: null, leftHalfPlane: null, backHalfPlane: null", script)
        self.assertIn("state.cutSurfaceGeometry = new THREE.SphereGeometry(", script)
        self.assertIn(
            "layer.outerRadius, SPHERE_WIDTH_SEGMENTS, SPHERE_HEIGHT_SEGMENTS",
            script,
        )
        self.assertIn(
            "createRadialFaceGeometry(layer.innerRadius, layer.outerRadius, CUT_FACE_PHI)",
            script,
        )
        self.assertIn("return {\n        layer, shell, faces: [face, sideFace], glow: 1, targetGlow: 1,", script)
        self.assertIn("const rightClip = cutaway ? [state.rightHalfPlane] : [];", script)
        self.assertIn(
            "const shellClip = cutaway ? [state.leftHalfPlane, state.backHalfPlane] : [];",
            script,
        )
        self.assertIn("const faceClip = cutaway ? [state.leftHalfPlane] : [];", script)
        self.assertIn("state.targetGlow = state.planet.id === \"earth\" ? 0.18 : 0.09;", script)
        for stale in (
            "CUT_CENTER", "CUT_HALF", "CUT_START", "CUT_LENGTH", "CUT_END",
            "CUT_EDGE_OVERLAP", "remapCutSurfaceUvs", "? 0.055",
        ):
            with self.subTest(stale=stale):
                self.assertNotIn(stale, script)

    def test_world_embeds_the_public_payload(self):
        html = self.client.get(reverse("core:world")).content.decode("utf-8")
        match = re.search(
            r'<script id="nova-space-content" type="application/json">(.*?)</script>',
            html,
            re.S,
        )
        self.assertIsNotNone(match)
        self.assertEqual(json.loads(match.group(1)), public_payload())

    def test_quiz_advances_through_every_question(self):
        script = (Path(settings.BASE_DIR) / "static/js/world-modules.js").read_text(
            encoding="utf-8"
        )
        self.assertIn("function advance() {", script)
        self.assertIn('ui.next.addEventListener("click", advance)', script)
        self.assertIn("state.index += 1;", script)
