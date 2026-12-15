// Video 1: the falling star that is not a star. One entry per narration line; most cut once, to a new idea.
// Frame layout (720x1280): Hindi key words 150-330, subject 350-850, English subtitles 895-1025.
import * as THREE from 'three';
import { cam, place, shake, kf, easeOut, easeInOut, range, lerp } from '/src/lib/anim.js';
import { V, rng, toy, mesh, canvasTex, glow } from '/src/lib/util.js';
import { chiku } from '/src/character.js';
import * as S from '/src/space.js';
import * as P from '/src/places.js';

const add = (scene, obj, pos) => { if (pos) obj.position.set(...pos); scene.add(obj); return obj; };
const hand = (c, pos, look, t, amp = 1) => { const [x, y, z] = shake(t, amp); place(c, [pos[0] + x, pos[1] + y, pos[2] + z], look); };
const path = (t, keys) => kf(t, keys, easeInOut);

// terrace with Chiku, shared by the opening, the ending and the cover
function terraceSet({ makeStage }) {
  const scene = makeStage({ theme: 'night', sun: 1.7, sunDir: [2.5, 4, 5], hemi: 1.0 });
  add(scene, S.stars(1600));
  add(scene, P.terrace());
  const kid = chiku(); add(scene, kid.root, [0, 0, 0.1]);
  add(scene, new THREE.PointLight(0xffc48a, 3.5, 6), [1.1, 1.6, 1.8]);
  add(scene, new THREE.PointLight(0x6f8cff, 5, 6), [-1.4, 1.5, -0.4]);
  return { scene, kid };
}
function stone(radius = 0.3, seed = 17) { return S.rock(radius, { seed, color: 0x9a8272, detail: 24 }); }

export const SHOTS = [
  // 1. hook: a streak is already crossing as we open, then the "star" turns out to be a stone
  { from: 0, to: 0, build(ctx) {
    const a = terraceSet(ctx), big = add(a.scene, S.meteor(0xffb860)), more = [0, 1, 2].map(() => add(a.scene, S.meteor()));
    const b = ctx.makeStage({ theme: 'night', sun: 2.6, sunDir: [-3, 2, 4] });
    add(b, S.stars(1200));
    const rock = add(b, stone(0.36)); const fire = add(b, S.emitter({ count: 320, size: 0.11, dir: V(0.8, 1, -0.2), spread: 0.22, speed: 3.2, life: 0.55 }));
    const halo = add(b, glow(0xff8a30, 1.7, 0.28));
    const c = cam(40);
    return { camera: c, get scene() { return this.live; }, live: a.scene, update(t, dur) {
      if (t < dur * 0.5) {
        this.live = a.scene;
        a.kid.act(t, { mood: 'wow', look: [0.5, 1], head: [-0.2, 0.12, 0], handR: [0.55, 1.42, 0.2], hop: Math.max(0, Math.sin(t * 9)) * 0.03 * (t < 0.4) });
        big.fly(0.2 + t * 0.52, V(-3.0, 4.6, -3), V(2.6, 1.7, -3), 0.55, 0.14);
        more.forEach((m, i) => m.fly((t + 0.3 * i) * 0.6, V(-1 + i * 1.6, 6.5, -8), V(-3 + i * 1.6, 3.6, -8), 0.4, 0.06));
        hand(c, [0.15, path(t, [[0, 0.95], [dur / 2, 1.2]]), path(t, [[0, 3.9], [dur / 2, 3.2]])], [0.05, 1.62, 0], t, 2);
        return { bloom: 0.75 };
      }
      this.live = b;
      const u = t - dur * 0.5;
      const k = easeOut(range(u, 0, 0.45));
      rock.position.set(lerp(-1.4, 0, k), lerp(-1.2, 0.15, k), 0); rock.rotation.set(t * 2.4, t * 1.7, t);
      rock.userData.heat(0.42, V(-0.7, -1, 0.4));
      fire.update(t, rock.position); halo.position.copy(rock.position);
      hand(c, [0, 0.1, path(u, [[0, 3.6], [1.2, 2.3]])], [0, 0.15, 0], t, 6);
      return { bloom: 0.55, blur: 0.05 * (1 - k) + 0.008 };
    } };
  } },

  // 2. real scale: grain and pebble on a one rupee coin, then Chiku holds the pebble out
  { from: 1, to: 1, build(ctx) {
    const a = ctx.makeStage({ theme: 'dusk', sun: 2.6, sunDir: [-2, 5, 3], hemi: 1.0, haze: 0.2 });
    const face = canvasTex(512, 512, x => {
      const g = x.createRadialGradient(200, 180, 30, 256, 256, 300); g.addColorStop(0, '#f4f6fa'); g.addColorStop(1, '#8f96a4'); x.fillStyle = g; x.fillRect(0, 0, 512, 512);
      x.strokeStyle = '#7d8491'; x.lineWidth = 12; x.beginPath(); x.arc(256, 256, 228, 0, 7); x.stroke();
      x.fillStyle = '#6a717e'; x.textAlign = 'center'; x.font = '700 230px Cap'; x.fillText('1', 256, 330); x.font = '700 90px Cap'; x.fillText('₹', 256, 130);
    });
    const metal = new THREE.MeshStandardMaterial({ color: 0xc9ced8, metalness: 0.75, roughness: 0.34 });
    const coin = new THREE.Mesh(new THREE.CylinderGeometry(0.62, 0.62, 0.075, 96), [metal, new THREE.MeshStandardMaterial({ map: face, metalness: 0.45, roughness: 0.4 }), metal]);
    coin.castShadow = coin.receiveShadow = true; coin.rotation.y = Math.PI / 2; add(a, coin);
    const table = add(a, mesh(new THREE.CircleGeometry(9, 64), toy(0x2a1f4a, { rimStrength: 0 }), [0, -0.05, 0])); table.rotation.x = -Math.PI / 2;
    const grain = add(a, S.rock(0.048, { seed: 9, color: 0xe8b56a, detail: 4, rough: 0.6, craters: 0 }));
    const pebble = add(a, stone(0.2));
    const b = terraceSet(ctx);
    const held = add(b.scene, stone(0.075, 17));
    const c = cam(34);
    return { camera: c, live: a, get scene() { return this.live; }, update(t, dur) {
      if (t < dur * 0.68) {
        this.live = a;
        const drop = (at, h) => { const u = Math.max(0, t - at); return t < at ? 9 : h + Math.abs(Math.cos(u * 11)) * Math.exp(-u * 7) * 0.7; };
        grain.position.set(-0.3, drop(-0.12, 0.08), 0.3); grain.rotation.y = t;
        pebble.position.set(0.34, drop(dur * 0.38, 0.2), 0.22); pebble.rotation.set(0.3, t * 0.5, 0);
        const zoom = easeInOut(range(t, dur * 0.3, dur * 0.45));
        hand(c, [lerp(-0.3, 0.05, zoom), lerp(0.75, 3.7, zoom), lerp(1.2, 3.0, zoom)], [lerp(-0.28, 0, zoom), 0.02, lerp(0.26, -0.05, zoom)], t, 1.5);
        return { bloom: 0.35 };
      }
      this.live = b.scene;
      const u = t - dur * 0.68;
      const reach = easeOut(range(u, 0, 0.35));
      const at = [lerp(0.3, 0.2, reach), lerp(0.7, 1.08, reach), lerp(0.15, 0.62, reach)];
      b.kid.act(t, { mood: 'grin', look: [0.1, -0.1], head: [0.04, -0.1, -0.08], handR: at });
      held.position.set(at[0], at[1] + 0.12, at[2] + 0.02); held.rotation.set(t, t * 1.4, 0);
      hand(c, [0.1, 1.32, path(u, [[0, 3.1], [1.2, 2.5]])], [0.06, 1.27, 0.1], t);
      return { bloom: 0.5 };
    } };
  } },

  // 3. speed, made physical: Delhi to Agra in five seconds
  { from: 2, to: 2, build({ makeStage }) {
    const scene = makeStage({ theme: 'space', sun: 1.2 });
    add(scene, S.stars(500));
    const map = add(scene, P.nightMap(1));
    const [from, to] = map.userData.cities;
    const rock = add(scene, stone(0.07)), m = add(scene, S.meteor(0xffa040));
    const fire = add(scene, S.emitter({ count: 260, size: 0.06, dir: V(-1, 0.25, -0.9), spread: 0.15, speed: 1.6, life: 0.5 }));
    const c = cam(44);
    return { scene, camera: c, update(t, dur) {
      const k = range(t, 0.6, 5.6); // the on-screen counter runs in true seconds
      const at = from.clone().lerp(to, k).add(V(0, 0.12 + Math.sin(k * Math.PI) * 0.5, 0));
      rock.position.copy(at); rock.rotation.set(t * 8, t * 6, 0); rock.userData.heat(0.9, to.clone().sub(from));
      fire.update(t, at, k < 1 ? 1 : 0.2);
      m.fly(Math.min(0.999, 0.001 + k), from.clone().add(V(0, 0.12, 0)), at, 0.7, 0.045);
      const close = t > 2.6 && t < 4.4; // closer on the stone for the middle of the trip
      if (close) hand(c, [at.x + 0.15, at.y + 1.7, at.z + 1.25], [at.x, at.y - 0.05, at.z], t, 3);
      else hand(c, [path(t, [[0, -0.55], [dur, 0.25]]), path(t, [[0, 3.6], [dur, 3.2]]), path(t, [[0, 2.3], [dur, 2.7]])], [0, 0.05, -0.55], t, 2);
      return { bloom: 0.7, big: { text: `${(k * 5).toFixed(1)} सेकंड`, y: 265 },
        tags: close ? [] : [{ text: 'दिल्ली', at: from.clone().add(V(0, 0.28, 0)) }, { text: 'आगरा', at: to.clone().add(V(0, 0.28, 0)) }] };
    } };
  } },

  // 4. entry: ride along as the stone turns molten and boils away
  { from: 3, to: 3, build({ makeStage }) {
    const scene = makeStage({ theme: 'heat', sun: 1.0, sunDir: [3, 3, 2], hemi: 0.5, haze: 0.5 });
    add(scene, S.stars(400));
    const planet = add(scene, S.earth(9), [0, -13.5, -7]);
    const rock = add(scene, stone(0.55));
    const air = Array.from({ length: 70 }, () => add(scene, S.meteor(0x9fc8ff)));
    const fire = add(scene, S.emitter({ count: 700, size: 0.17, dir: V(0.12, 1, -0.1), spread: 0.3, speed: 4.2, life: 0.55, color: 0xff7a20 }));
    const bits = add(scene, S.emitter({ count: 120, size: 0.08, dir: V(0.4, 1, 0.2), spread: 0.8, speed: 2.6, life: 0.8, color: 0xffd27a, seed: 41 }));
    const shock = add(scene, glow(0xff6a18, 2.4, 0.6));
    const light = add(scene, new THREE.PointLight(0xff6a18, 14, 6));
    const c = cam(44);
    return { scene, camera: c, update(t, dur) {
      const hot = easeInOut(range(t, 0.1, dur * 0.55)), size = path(t, [[0, 1], [dur * 0.5, 0.92], [dur, 0.45]]);
      const jit = 0.015 + hot * 0.025;
      rock.position.set(Math.sin(t * 37) * jit, 0.1 + Math.sin(t * 51) * jit, 0); rock.scale.setScalar(size); rock.rotation.set(t * 1.8, t * 1.1, t * 0.6);
      rock.userData.heat(hot * 0.62, V(0, -1, 0.35));
      fire.update(t, rock.position.clone().add(V(0, 0.15, -0.1)), 0.2 + hot * 0.45);
      bits.update(t, rock.position, hot);
      shock.position.copy(rock.position).add(V(0, -0.5 * size, 0.1)); shock.scale.setScalar((1.2 + hot * 1.6) * size); shock.material.opacity = hot * 0.24;
      light.position.copy(rock.position).add(V(0, -0.9, 0.8)); light.intensity = 3 + hot * 11;
      air.forEach((m, i) => {
        const x = ((i * 0.618) % 1) * 4 - 2, z = ((i * 0.371) % 1) * 2.4 - 1.6, near = Math.abs(x) < 0.55 && Math.abs(z) < 0.5;
        const end = near ? V(x * size, 0.1 - 0.55 * size, z * 0.5) : V(x * 1.25, 3.2, z);
        m.fly((t * (1.9 + (i % 3) * 0.3) + i * 0.137) % 1, V(x * 1.1, -3.4, z), end, 0.14, 0.008);
      });
      const two = t > dur * 0.55;
      planet.visible = !two;
      if (two) hand(c, [-1.2, -0.4, path(t, [[dur * 0.55, 3.0], [dur, 2.3]])], [0.05, 0.3, 0], t, 9);
      else hand(c, [0.5, 0.9, path(t, [[0, 5.2], [dur * 0.55, 3.9]])], [0, 0.15, 0], t, 6);
      return { bloom: 0.45 + hot * 0.1, exposure: 0.92, blur: 0.012 + hot * 0.015 };
    } };
  } },

  // 5. altitude: climb from the peak to where the streaks die
  { from: 4, to: 4, build({ makeStage }) {
    const scene = makeStage({ theme: 'night', sun: 2.2, sunDir: [-4, 3, 4], hemi: 0.6 });
    add(scene, S.stars(1400)); add(scene, S.moon(0.45), [2.2, 5.6, -7]);
    add(scene, P.mountain(2.4, 2), [0, -1.6, 0]);
    add(scene, P.mountain(1.4, 8), [-1.6, -2.1, -1.2]);
    add(scene, P.mountain(1.7, 13), [1.8, -1.95, -1.8]);
    const LINE = 3.6;
    const layer = add(scene, new THREE.Mesh(new THREE.PlaneGeometry(14, 0.9), new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
      vertexShader: `varying vec2 u; void main(){ u = uv; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
      fragmentShader: `varying vec2 u; void main(){ float d = abs(u.y-0.5)*2.0; gl_FragColor = vec4(0.35,0.75,1.0, pow(max(0.0, 1.0-d),3.0)*0.55); }` })), [0, LINE, -0.6]);
    const ms = Array.from({ length: 10 }, () => add(scene, S.meteor())), pops = ms.map(() => add(scene, glow(0xffd9a0, 0.5, 0)));
    const c = cam(46);
    return { scene, camera: c, update(t, dur) {
      ms.forEach((m, i) => {
        const x = ((i * 0.618) % 1) * 3.6 - 1.8, k = (t * 0.95 + i * 0.173) % 1.35;
        m.fly(k, V(x + 1.1, LINE + 2.6, 0), V(x, LINE, 0), 0.4, 0.045);
        const boom = k >= 1 ? (k - 1) / 0.35 : -1;
        pops[i].position.set(x, LINE, 0.1); pops[i].material.opacity = boom < 0 ? 0 : 1 - boom; pops[i].scale.setScalar(0.25 + boom * 0.8);
      });
      layer.material.visible = true;
      const y = path(t, [[0, -0.5], [dur * 0.25, -0.4], [dur * 0.7, 2.6]]);
      hand(c, [0, y, path(t, [[0, 5.6], [dur, 7.4]])], [0, y + 0.15, 0], t, 3);
      const tags = [{ text: 'माउंट एवरेस्ट · 9 किमी', at: V(0, -0.2, 1) }];
      if (t > dur * 0.45) tags.push({ text: 'यहीं खत्म · लगभग 50–60 किमी', at: V(0, LINE - 0.5, 0) });
      return { bloom: 0.75, tags };
    } };
  } },

  // 6. twist: comets usually do this
  { from: 5, to: 5, build({ makeStage }) {
    const scene = makeStage({ theme: 'space', sun: 2.8, sunDir: [-5, -2, 4], haze: 1.1 });
    add(scene, S.stars(1600));
    const co = add(scene, S.comet(0.5));
    const c = cam(42);
    return { scene, camera: c, update(t, dur) {
      co.position.set(path(t, [[0, -0.95], [dur * 0.3, -0.4], [dur, 0.05]]), path(t, [[0, -0.7], [dur * 0.3, -0.25], [dur, 0]]), 0);
      const two = t > dur * 0.6;
      if (two) hand(c, [co.position.x - 0.3, co.position.y - 0.4, path(t, [[dur * 0.6, 4.2], [dur, 3.2]])], [co.position.x + 0.15, co.position.y + 0.2, 0], t, 3);
      else hand(c, [0.5, 0.5, 8.5], [0.35, 0.35, 0], t, 3);
      return { bloom: 0.7, tags: two ? [] : [{ text: 'धूमकेतु = बर्फ़ + धूल', at: co.position.clone().add(V(0, -1.0, 0)) }] };
    } };
  } },

  // 7. the real parent: a rock, five kilometres wide
  { from: 6, to: 6, build({ makeStage }) {
    const a = makeStage({ theme: 'space', sun: 3.4, sunDir: [-5, 2, 3], hemi: 0.45 });
    add(a, S.stars(1600));
    const ast = add(a, S.rock(1.0, { seed: 61, detail: 56, craters: 22 }));
    const bits = Array.from({ length: 40 }, (_, i) => add(a, S.rock(0.018 + (i % 5) * 0.012, { seed: 70 + i, detail: 3, craters: 0, rough: 0.6 })));
    const dust = add(a, S.emitter({ count: 500, size: 0.05, color: 0xc8a888, dir: V(1, -0.2, 0.3), spread: 0.5, speed: 1.1, life: 1.8, opacity: 0.7 }));
    const b = makeStage({ theme: 'night', sun: 2.6, sunDir: [-4, 4, 4], hemi: 0.7 });
    add(b, S.stars(900));
    const r = rng(4), win = new THREE.MeshBasicMaterial({ color: 0xffcf80, toneMapped: false }), wall = new THREE.MeshBasicMaterial({ color: 0x343272 });
    for (let i = 0; i < 150; i++) {
      const w = 0.07 + r() * 0.1, h = 0.08 + r() ** 3 * 0.45, x = (r() - .5) * 5, z = (r() - .5) * 2.4;
      add(b, new THREE.Mesh(new THREE.BoxGeometry(w, h, w), wall), [x, h / 2 - 1.3, z]);
      for (let k = 0; k < h * 26; k++) add(b, new THREE.Mesh(new THREE.PlaneGeometry(0.012, 0.016), win), [x + (r() - .5) * w * 0.8, r() * h - 1.3, z + w / 2 + 0.002]);
    }
    const over = add(b, S.rock(0.95, { seed: 61, detail: 56, craters: 22 }));
    add(b, new THREE.PointLight(0xffb070, 14, 6), [0.8, -0.6, 1.6]);
    add(b, glow(0xff9a50, 4.5, 0.3), [0, -1.3, -1.6]);
    const c = cam(40);
    return { camera: c, live: a, get scene() { return this.live; }, update(t, dur) {
      if (t < dur * 0.58) {
        this.live = a;
        ast.rotation.set(0.3, t * 0.5, 0.15);
        bits.forEach((m, i) => { const q = i * 2.39 + t * 0.22, d = 1.3 + (i % 7) * 0.13; m.position.set(Math.cos(q) * d, Math.sin(i * 1.7) * 0.6, Math.sin(q) * d); m.rotation.set(t, t * 1.3 + i, 0); });
        dust.update(t + 3, V(0.7, 0, 0));
        hand(c, [path(t, [[0, -3.5], [1.1, 0.3]]), 0.4, path(t, [[0, 9], [1.1, 5.4], [dur, 4.4]])], [0, 0, 0], t, 2);
        return { bloom: 0.45, tags: t > 0.7 ? [{ text: 'एस्टेरॉयड 3200 फेथॉन', at: V(0, -1.35, 0) }] : [] };
      }
      this.live = b;
      const u = t - dur * 0.58;
      over.position.set(0, path(u, [[0, 0.85], [0.8, 0.55]]), 0); over.rotation.set(0.2, t * 0.18, 0.1);
      hand(c, [0, -0.55, path(u, [[0, 4.6], [dur * 0.42, 5.4]])], [0, -0.05, 0], t, 2);
      return { bloom: 0.55, tags: [{ text: '← लगभग 5 किमी →', at: V(0, -0.55, 1) }] };
    } };
  } },

  // 8. it grazes the Sun
  { from: 7, to: 7, build({ makeStage }) {
    const scene = makeStage({ theme: 'heat', sun: 0.5, hemi: 0.35, haze: 0.35 });
    add(scene, S.stars(400));
    const star = add(scene, S.sun(2.6), [-2.6, 2.7, -5]);
    const ast = add(scene, S.rock(0.62, { seed: 61, detail: 48, craters: 18 }));
    const fume = add(scene, S.emitter({ count: 380, size: 0.09, color: 0xffb050, dir: V(1, -0.75, 0.5), spread: 0.35, speed: 1.4, life: 1.2 }));
    const light = add(scene, new THREE.PointLight(0xff8a30, 20, 14), [-1.6, 1.6, 0.4]);
    const c = cam(42);
    return { scene, camera: c, update(t, dur) {
      const k = easeInOut(range(t, 0, dur * 0.8));
      ast.position.set(lerp(0.6, -0.1, k), lerp(-0.55, 0.05, k), 0); ast.rotation.set(t * 0.3, t * 0.45, 0);
      ast.userData.heat(k * 0.75, star.position.clone().sub(ast.position).normalize());
      fume.update(t, ast.position, k); light.intensity = 5 + k * 25;
      if (t > dur * 0.55) hand(c, [ast.position.x + 0.9, ast.position.y - 0.5, path(t, [[dur * 0.55, 3.8], [dur, 2.9]])], [ast.position.x - 0.15, ast.position.y + 0.25, 0], t, 4);
      else hand(c, [0, 0.3, 7], [-0.25, 0.45, 0], t, 3);
      return { bloom: 0.5, big: { text: `${Math.round(lerp(100, 750, k) / 10) * 10}°C`, y: 180 } };
    } };
  } },

  // 9. the open question
  { from: 8, to: 8, build({ makeStage }) {
    const scene = makeStage({ theme: 'space', sun: 2.6, sunDir: [-2, 3, 5] });
    add(scene, S.stars(1600)); add(scene, S.sun(0.42));
    const orbit = a => V(Math.cos(a) * 2.6 - 1.0, Math.sin(a) * 0.35, Math.sin(a) * 1.5);
    const r = rng(99), n = 5200, pos = new Float32Array(n * 3);
    for (let i = 0; i < n; i++) orbit(r() * Math.PI * 2).add(V(r() - .5, r() - .5, r() - .5).multiplyScalar(0.06 + r() ** 3 * 0.5)).toArray(pos, i * 3);
    const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    add(scene, new THREE.Points(geo, new THREE.PointsMaterial({ map: glow().material.map, color: 0xffbf80, size: 0.045, transparent: true, opacity: 0.85, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false })));
    const ast = add(scene, S.rock(0.24, { seed: 61, detail: 20 }));
    const c = cam(42);
    return { scene, camera: c, update(t, dur) {
      ast.position.copy(orbit(0.75 + t * 0.35)); ast.rotation.set(t, t * 1.4, 0);
      geo.setDrawRange(0, Math.floor(n * (0.2 + 0.8 * easeOut(range(t, 0, dur * 0.5)))));
      const two = t > dur * 0.55;
      if (two) hand(c, [ast.position.x + 0.15, ast.position.y + 0.15, ast.position.z + path(t, [[dur * 0.55, 2.0], [dur, 1.45]])], [ast.position.x, ast.position.y + 0.08, ast.position.z], t, 2);
      else hand(c, [-0.3, path(t, [[0, 4.4], [dur * 0.55, 2.8]]), 8.0], [-0.5, 0, 0], t, 2);
      return { bloom: 0.6, big: two ? { text: '?', y: 330 } : null };
    } };
  } },

  // 10. pay-off: wish, streak, grin (loops back to the opening sky)
  { from: 9, to: 9, build(ctx) {
    const a = terraceSet(ctx), big = add(a.scene, S.meteor(0xffb860)), more = [0, 1, 2].map(() => add(a.scene, S.meteor()));
    const c = cam(38);
    return { scene: a.scene, camera: c, update(t, dur) {
      const open = t > dur * 0.62;
      a.kid.act(t, open ? { mood: 'grin', head: [0.02, 0, 0.1], handR: [0.42, 1.12, 0.3] }
        : { mood: 'wish', head: [-0.1, 0, -0.06], handL: [-0.045, 0.82, 0.3], handR: [0.045, 0.82, 0.3] });
      big.fly((t - dur * 0.25) / 1.5, V(-2.8, 4.4, -3), V(2.6, 2.0, -3), 0.5, 0.12);
      more.forEach((m, i) => m.fly((t - 0.4 * i) * 0.45, V(-1 + i * 1.7, 6.6, -8), V(-3 + i * 1.7, 3.6, -8), 0.4, 0.055));
      if (open) hand(c, [-0.15, 1.35, path(t, [[dur * 0.62, 2.5], [dur, 2.15]])], [0, 1.35, 0.1], t);
      else hand(c, [0.2, 1.25, path(t, [[0, 4.0], [dur * 0.62, 3.0]])], [0, 1.45, 0], t);
      return { bloom: 0.7 };
    } };
  } },
];

// composed cover: surprised face, the glowing "star" held out, streak behind
export function THUMB(ctx) {
  const a = terraceSet(ctx), big = add(a.scene, S.meteor(0xffa040));
  const held = add(a.scene, stone(0.18));
  add(a.scene, glow(0xff8a20, 0.7, 0.3), [0.27, 1.07, 0.4]);
  const c = cam(36);
  return { scene: a.scene, camera: c, update(t) {
    a.kid.act(t, { mood: 'wow', look: [0.2, -0.3], head: [0.02, -0.08, -0.1], handR: [0.27, 0.92, 0.55] });
    held.position.set(0.27, 1.07, 0.6); held.userData.heat(0.28, V(-0.5, -1, 0.3));
    big.fly(0.62, V(-3.2, 4.2, -3), V(2.4, 1.6, -3), 0.6, 0.11);
    place(c, [0.05, 1.3, 2.75], [0.04, 1.34, 0]);
    return { bloom: 0.35, exposure: 0.9 };
  } };
}
