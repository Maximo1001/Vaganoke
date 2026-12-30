import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
const lector = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
export const modelo = (nombre, avance) => lector.loadAsync(new URL(`modelos/${nombre}.glb`, document.baseURI).href, avance);
