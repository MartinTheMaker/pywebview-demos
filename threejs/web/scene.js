import * as THREE from "./three.module.min.js";

const get = id => document.getElementById(id);
const canvas = document.querySelector("canvas");
const count = get("count"), angle = get("angle");
const status = get("status");

function start() {
    const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true });
    renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
    const camera = new THREE.OrthographicCamera(-1, 1, 1, -1, 0.1, 10);
    camera.position.z = 4;
    new ResizeObserver(() => {
        const w = canvas.clientWidth, h = canvas.clientHeight;
        if (!w || !h) return;
        const scale = 1.18 / Math.min(w, h);
        camera.left = -w * scale;
        camera.right = w * scale;
        camera.top = h * scale;
        camera.bottom = -h * scale;
        camera.updateProjectionMatrix();
        renderer.setSize(w, h, false);
    }).observe(canvas);

    const scene = new THREE.Scene();
    const light = new THREE.DirectionalLight(0xffeed9, 2.8);
    light.position.set(-3, 5, 4);
    scene.add(light, new THREE.HemisphereLight(0xffffff, 0x508796, 1.6));
    const seeds = new THREE.InstancedMesh(
        new THREE.SphereGeometry(1, 24, 16),
        new THREE.MeshStandardMaterial({ roughness: 0.32 }), Number(count.max)
    );
    seeds.count = 0;
    scene.add(seeds);

    let revision = 0;
    async function update() {
        const request = ++revision;
        const n = count.valueAsNumber;
        get("total").value = n;
        get("degrees").value = angle.valueAsNumber.toFixed(2).replace(".", ",") + "°";
        try {
            const points = await window.pywebview.api.spiral(n, angle.valueAsNumber);
            if (request !== revision) return;
            const size = 0.83 / Math.sqrt(n);
            const matrix = new THREE.Matrix4().makeScale(size, size, size);
            const color = new THREE.Color();
            points.forEach(([x, y, z], i) => {
                seeds.setMatrixAt(i, matrix.setPosition(x, y, z));
                seeds.setColorAt(i, color.setHSL(0.055 + 0.47 * i / n, 0.75, 0.58));
            });
            seeds.count = n;
            seeds.instanceMatrix.needsUpdate = seeds.instanceColor.needsUpdate = true;
            seeds.computeBoundingSphere();
            status.textContent = "Ziehen zum Drehen · Mausrad zum Zoomen";
        } catch (error) {
            if (request === revision) status.textContent = error.message;
        }
    }

    let spinning = !matchMedia("(prefers-reduced-motion: reduce)").matches;
    function setSpin(value) {
        spinning = value;
        get("spin").textContent = value ? "Pause" : "Drehen";
    }
    setSpin(spinning);
    get("spin").onclick = () => setSpin(!spinning);
    count.oninput = angle.oninput = update;
    get("reset").onclick = () => {
        count.value = count.defaultValue;
        angle.value = angle.defaultValue;
        seeds.rotation.set(-0.45, 0, 0);
        camera.zoom = 1;
        camera.updateProjectionMatrix();
        update();
    };
    canvas.onpointerdown = event => canvas.setPointerCapture(event.pointerId);
    canvas.onpointermove = event => {
        if (!canvas.hasPointerCapture(event.pointerId)) return;
        seeds.rotation.y += event.movementX * 0.01;
        seeds.rotation.x += event.movementY * 0.01;
    };
    canvas.onwheel = event => {
        event.preventDefault();
        camera.zoom = THREE.MathUtils.clamp(camera.zoom * Math.exp(-event.deltaY * 0.001), 0.5, 4);
        camera.updateProjectionMatrix();
    };
    let previous = 0;
    renderer.setAnimationLoop(time => {
        if (spinning) seeds.rotation.z += Math.min(time - previous, 100) * 0.00015;
        previous = time;
        renderer.render(scene, camera);
    });
    get("reset").click();
}

function initialize() {
    try {
        start();
    } catch (error) {
        status.textContent = "3D-Start fehlgeschlagen. Bitte WebGL 2 prüfen. " + error.message;
    }
}
if (window.pywebview?.api?.spiral) initialize();
else window.addEventListener("pywebviewready", initialize, { once: true });
