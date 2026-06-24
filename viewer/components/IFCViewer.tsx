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

        
    })
    return(
        <div></div>    
    )
}