'use client'

import { useEffect, useRef } from 'react'
import * as THREE from 'three'
import * as OBC from '@thatopen/components'
import Stats from 'stats.js'

interface IFCViewerProps {
  ifcFile: File | null
}

export default function IFCViewer({ ifcFile }: IFCViewerProps) {
  const containerRef = useRef<HTMLDivElement>(null)
  const componentsRef = useRef<OBC.Components | null>(null)
  const worldRef = useRef<OBC.SimpleWorld<OBC.SimpleScene, OBC.OrthoPerspectiveCamera, OBC.SimpleRenderer> | null>(null)

  useEffect(() => {
    if (!containerRef.current) return

    const setup = async () => {
      const components = new OBC.Components()
      componentsRef.current = components

      const worlds = components.get(OBC.Worlds)
      type MyWorld = OBC.SimpleWorld<OBC.SimpleScene, OBC.OrthoPerspectiveCamera, OBC.SimpleRenderer>
      const world = worlds.create() as unknown as MyWorld
      worldRef.current = world

      world.scene = new OBC.SimpleScene(components)
      world.scene.setup()
      world.scene.three.background = new THREE.Color(0x1a1a1a)

      world.renderer = new OBC.SimpleRenderer(components, containerRef.current!)

      world.camera = new OBC.OrthoPerspectiveCamera(components)
      await world.camera.controls.setLookAt(78, 20, -2.2, 26, -4, 25)

      components.init()

      components.get(OBC.Grids).create(world)

      //stats
      const stats = new Stats();
      stats.showPanel(2);
      document.body.append(stats.dom);
      stats.dom.style.left = "0px";
      stats.dom.style.zIndex = "unset";
      world.renderer.onBeforeUpdate.add(() => stats.begin());
      world.renderer.onAfterUpdate.add(() => stats.end());

      // setup fragments exactly like the docs
      const workerUrl = await OBC.FragmentsManager.getWorker()
      const fragments = components.get(OBC.FragmentsManager)
      fragments.init(workerUrl)

      world.camera.controls.addEventListener('update', () => fragments.core.update())

      fragments.list.onItemSet.add(({ value: model }) => {
        model.useCamera(world.camera.three)
        world.scene.three.add(model.object)
        fragments.core.update(true)
      })

      fragments.core.models.materials.list.onItemSet.add(({ value: material }) => {
        if (!('isLodMaterial' in material && material.isLodMaterial)) {
          material.polygonOffset = true
          material.polygonOffsetUnits = 1
          material.polygonOffsetFactor = Math.random()
        }
      })

      const handleResize = () => {
        world.renderer?.resize()
        world.camera?.updateAspect()
      }
      window.addEventListener('resize', handleResize)
    }

    setup().catch(console.error)

    return () => {
      window.removeEventListener('resize', () => {})
      componentsRef.current?.dispose()
    }
  }, [])

  useEffect(() => {
    if (!ifcFile || !componentsRef.current || !worldRef.current) return

    const loadIFC = async () => {
      console.log('Loading IFC file:', ifcFile.name)

      const components = componentsRef.current!
      const world = worldRef.current!

      const ifcLoader = components.get(OBC.IfcLoader)
      await ifcLoader.setup({
        autoSetWasm: false,
        wasm: {
          path: 'https://unpkg.com/web-ifc@0.0.77/',
          absolute: true,
        }
      })

      const buffer = await ifcFile.arrayBuffer()
      const data = new Uint8Array(buffer)
      await ifcLoader.load(data, true, ifcFile.name)

      // fit camera to model after loading
      await world.camera.fitToItems()

      console.log('IFC model loaded successfully')
    }

    loadIFC().catch(console.error)
  }, [ifcFile])

  return (
    <div
      ref={containerRef}
      tabIndex={0}
      style={{ width: '100%', height: '100vh', outline: 'none' }}
    />
  )
}