'use client'

import { useEffect, useRef } from 'react'
import * as THREE from 'three'
import * as OBC from '@thatopen/components'
import * as FRAGS from '@thatopen/fragments'
import Stats from 'stats.js'

interface IFCViewerProps {
  ifcFile: File | null
  onItemClick: (data: FRAGS.ItemData | null) => void
  viewerRef?: React.MutableRefObject<{ resetVisibility: () => void } | null>
}

export default function IFCViewer({ ifcFile, onItemClick, viewerRef }: IFCViewerProps) {
  const containerRef = useRef<HTMLDivElement>(null)
  const hasInitialized = useRef(false)
  const setupPromiseRef = useRef<Promise<{
    components: OBC.Components
    world: OBC.SimpleWorld<OBC.SimpleScene, OBC.OrthoPerspectiveCamera, OBC.SimpleRenderer>
    ifcLoader: OBC.IfcLoader
    handleClick: (e: MouseEvent) => Promise<void>
    handleResize: () => void
  }> | null>(null)
  const onItemClickRef = useRef(onItemClick)

  useEffect(() => {
    onItemClickRef.current = onItemClick
  }, [onItemClick])

  useEffect(() => {
    if (!containerRef.current || hasInitialized.current) return
    hasInitialized.current = true

    const setup = async () => {
      console.log('SETUP Called')
      const components = new OBC.Components()

      const worlds = components.get(OBC.Worlds)
      type MyWorld = OBC.SimpleWorld<OBC.SimpleScene, OBC.OrthoPerspectiveCamera, OBC.SimpleRenderer>
      const world = worlds.create() as unknown as MyWorld

      world.scene = new OBC.SimpleScene(components)
      world.scene.setup()
      world.scene.three.background = new THREE.Color(0x1a1a1a)

      world.renderer = new OBC.SimpleRenderer(components, containerRef.current!)

      world.camera = new OBC.OrthoPerspectiveCamera(components)
      await world.camera.controls.setLookAt(78, 20, -2.2, 26, -4, 25)

      components.init()

      components.get(OBC.Grids).create(world)

      // stats
      const stats = new Stats()
      stats.showPanel(2)
      document.body.append(stats.dom)
      stats.dom.style.left = '0px'
      stats.dom.style.zIndex = 'unset'
      world.renderer.onBeforeUpdate.add(() => stats.begin())
      world.renderer.onAfterUpdate.add(() => stats.end())

      // fragments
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

      // ifc loader
      const ifcLoader = components.get(OBC.IfcLoader)
      await ifcLoader.setup({
        autoSetWasm: false,
        wasm: {
          path: 'https://unpkg.com/web-ifc@0.0.77/',
          absolute: true,
        }
      })

      // hider for isolation
      const hider = components.get(OBC.Hider)

      // expose reset visibility to parent via ref
      if (viewerRef) {
        viewerRef.current = {
          resetVisibility: async () => {
            await hider.set(true)
            await fragments.core.update(true)
          }
        }
      }

      // click handler
      const handleClick = async (e: MouseEvent) => {
        const casters = components.get(OBC.Raycasters)
        const caster = casters.get(world)
        const result = await caster.castRay() as any

        if (!result) {
          await hider.set(true)
          await fragments.core.update(true)
          onItemClickRef.current(null)
          return
        }

        const modelId = result.fragments.modelId
        const model = fragments.list.get(modelId)
        if (!model) return

        const modelIdMap: OBC.ModelIdMap = {
          [modelId]: new Set([result.localId])
        }
        await hider.isolate(modelIdMap)
        await fragments.core.update(true)

        const [data] = await model.getItemsData([result.localId])
        onItemClickRef.current(data)
      }
      containerRef.current!.addEventListener('click', handleClick)

      const handleResize = () => {
        world.renderer?.resize()
        world.camera?.updateAspect()
      }
      window.addEventListener('resize', handleResize)

      return { components, world, ifcLoader, handleClick, handleResize }
    }

    setupPromiseRef.current = setup().then((result) => {
      console.log('SETUP COMPLETE')
      return result!
    }).catch((err) => {
      console.error('SETUP FAILED:', err)
      throw err
    })

    return () => {
      setupPromiseRef.current?.then(({ components, handleClick, handleResize }) => {
        containerRef.current?.removeEventListener('click', handleClick)
        window.removeEventListener('resize', handleResize)
        components.dispose()
      })
    }
  }, [])

  useEffect(() => {
    if (!ifcFile || !setupPromiseRef.current) return

    const load = async () => {
      const { world, ifcLoader } = await setupPromiseRef.current!

      console.log('Loading IFC file:', ifcFile.name)

      const buffer = await ifcFile.arrayBuffer()
      const data = new Uint8Array(buffer)
      await ifcLoader.load(data, true, ifcFile.name)

      await world.camera.fitToItems()

      console.log('IFC model loaded successfully')
    }

    load().catch(console.error)
  }, [ifcFile])

  return (
    <div
      ref={containerRef}
      tabIndex={0}
      style={{ width: '100%', height: '100vh', outline: 'none' }}
    />
  )
}