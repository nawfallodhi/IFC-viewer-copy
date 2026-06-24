'use client'

import { use, useEffect, useRef } from "react"
import * as THREE from 'three'
import { IFCLoader } from "web-ifc-three"
import { OrbitControls } from "three/examples/jsm/Addons.js"

export default function IFCViewer() {
    const containerRef = useRef<HTMLDivElement>(null)

    useEffect(()=>{
        if(!containerRef.current){
            return
        }

        //Setting up the scene/environment
        const scene = new THREE.Scene()
        scene.background = new THREE.Color(0x1a1a1a) //Can change

        // Camera

        const camera = new THREE.PerspectiveCamera(
            75,
            containerRef.current.clientWidth / containerRef.current.clientHeight,
            0.1,
            1000
        )
        camera.position.set(10,10,10)
        camera.lookAt(0,0,0)

        // Renderer
        const renderer = new THREE.WebGLRenderer({antialias: true})
        renderer.setSize(
            containerRef.current.clientWidth,
            containerRef.current.clientHeight
        )
        containerRef.current.appendChild(renderer.domElement)

        // Lighting
        const ambientLight = new THREE.AmbientLight(0xffffff,0.5)
        scene.add(ambientLight)

        const directionalLight = new THREE.DirectionalLight(0xffffff,1)
        directionalLight.position.set(10,20,10)
        scene.add(directionalLight)

        //Controls
        const controls = new OrbitControls(camera, renderer.domElement)
        controls.enableDamping = true
        controls.dampingFactor = 0.05

        //IFC Loader
        const ifcLoader = new IFCLoader()
        ifcLoader.ifcManager.setWasmPath('/wasm/')

        //Animation loop?
        const animate = () => {
        requestAnimationFrame(animate)
            controls.update()
            renderer.render(scene, camera)
        }
        animate()

        //HANDLE WINDOW RESIZE
        const handleResize = () => {
            if (!containerRef.current){
                return
            } 
            camera.aspect = containerRef.current.clientWidth / containerRef.current.clientHeight
            camera.updateProjectionMatrix()
            renderer.setSize(
                containerRef.current.clientWidth,
                containerRef.current.clientHeight
            )
        }
        window.addEventListener('resize', handleResize)

        // cleaning it all up
        return () => {
            window.removeEventListener('resize', handleResize)
            renderer.dispose()
            containerRef.current?.removeChild(renderer.domElement)
        }
    }, [])
    return(
        <div
            ref={containerRef}
            style={{width:'100%',height: '100vh'}}
        />    
    )
}