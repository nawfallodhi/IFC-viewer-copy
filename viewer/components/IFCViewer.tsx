'use client'

import { useEffect, useRef } from 'react'
import * as THREE from 'three'
import * as OBC from '@thatopen/components'
import * as FRAGS from '@thatopen/fragments'
import Stats from 'stats.js'
import { Clash } from '../lib/mockClashes'

interface IFCViewerProps {
  ifcFile: File | null
  onItemClick: (data: FRAGS.ItemData | null) => void
  onCategoriesLoaded?: (categories: string[]) => void
  viewerRef?: React.MutableRefObject<{
    resetVisibility: () => void
    toggleCategory: (category: string, visible: boolean) => void
    isolateCategories: (categories: string[]) => void
    addClashMarkers:(clashes: Clash[]) => void
    focusClash: (clash:Clash) => void
    clearModel: () => Promise<void>
  } | null>
}

export default function IFCViewer({ ifcFile, onItemClick, onCategoriesLoaded, viewerRef }: IFCViewerProps) {
  const containerRef = useRef<HTMLDivElement>(null)
  const hasInitialized = useRef(false)
  const setupPromiseRef = useRef<Promise<{
    components: OBC.Components
    world: OBC.SimpleWorld<OBC.SimpleScene, OBC.OrthoPerspectiveCamera, OBC.SimpleRenderer>
    ifcLoader: OBC.IfcLoader
    handleClick: (e: MouseEvent) => Promise<void>
    handleResize: () => void
    disposeClashMarkers : () => void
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

      let stats: Stats | null = null

      if (process.env.NODE_ENV === 'development'){
        stats = new Stats()
        stats.showPanel(2)
        document.body.append(stats.dom)
        stats.dom.style.left = '0px'
        stats.dom.style.zIndex = 'unset'

        world.renderer.onBeforeUpdate.add(() => stats?.begin())
        world.renderer.onAfterUpdate.add(() => stats?.end())
      }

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
          material.polygonOffsetFactor = 1
        }
      })

      const ifcLoader = components.get(OBC.IfcLoader)
      await ifcLoader.setup({
        autoSetWasm: false,
        wasm: {
          path: 'https://unpkg.com/web-ifc@0.0.77/',
          absolute: true,
        }
      })

      const hider = components.get(OBC.Hider)

      //clash marker systems

      const clashMarkers: THREE.Mesh[] = []

      const disposeClashMarkers = () => {
        for (const marker of clashMarkers) {
          world.scene.three.remove(marker)
          marker.geometry.dispose()

          if (Array.isArray(marker.material)) {
            marker.material.forEach(material => material.dispose())
          } else {
            marker.material.dispose()
          }
        }

        clashMarkers.length = 0
      }

      const severityColor = (severity:string)=>{
        if(severity === 'critical') return 0xff3333
        if(severity === 'warning') return 0xffaa00
        return 0x33cc66 //if code resolved
      }

      if (viewerRef) {
        viewerRef.current = {
          resetVisibility: async () => {
            await hider.set(true)
            await fragments.core.update(true)
          },
          toggleCategory: async (category: string, visible: boolean) => {
            const modelIdMap: OBC.ModelIdMap = {}
            for (const [, model] of fragments.list) {
              const items = await model.getItemsOfCategories([new RegExp(`^${category}$`)])
              const localIds = Object.values(items).flat()
              modelIdMap[model.modelId] = new Set(localIds)
            }
            await hider.set(visible, modelIdMap)
            await fragments.core.update(true)
          },
          isolateCategories: async (categories: string[]) => {
            const modelIdMap: OBC.ModelIdMap = {}
            const categoriesRegex = categories.map(cat => new RegExp(`^${cat}$`))
            for (const [, model] of fragments.list) {
              const items = await model.getItemsOfCategories(categoriesRegex)
              const localIds = Object.values(items).flat()
              modelIdMap[model.modelId] = new Set(localIds)
            }
            await hider.isolate(modelIdMap)
            await fragments.core.update(true)
          },
          addClashMarkers: (clashes: Clash[]) => {
            // remove existing markers
            disposeClashMarkers()

            // add new markers
            for (const clash of clashes) {
              const geometry = new THREE.SphereGeometry(0.3, 16, 16)
              const material = new THREE.MeshStandardMaterial({
                color: severityColor(clash.severity),
                emissive: severityColor(clash.severity),
                emissiveIntensity: 0.3,
                transparent: true,
                opacity: 0.85
              })
              const sphere = new THREE.Mesh(geometry, material)
              sphere.position.set(clash.position.x, clash.position.y, clash.position.z)
              sphere.name = `clash-${clash.id}`
              world.scene.three.add(sphere)
              clashMarkers.push(sphere)
            }

            fragments.core.update(true)
          },

          focusClash: (clash: Clash) => {
            const { x, y, z } = clash.position
            world.camera.controls.setLookAt(
              x + 5, y + 5, z + 5,
              x, y, z,
              true
            )
          },

          clearModel: async () => {
            for (const marker of clashMarkers) {
              world.scene.three.remove(marker)
              marker.geometry.dispose()

              if (marker.material instanceof THREE.Material) {
                marker.material.dispose()
              }
            }

            clashMarkers.length = 0

            for (const [modelId, model] of fragments.list) {
              world.scene.three.remove(model.object)
              fragments.list.delete(modelId)
            }

            await fragments.core.update(true)
          }
        }
      }

      interface RaycastResult {
        localId: number
        fragments: {
          modelId: string
        }
      }

      const handleClick = async () => {
        const casters = components.get(OBC.Raycasters)
        const caster = casters.get(world)
        const result = await caster.castRay() as RaycastResult | null

        if (!result) {
          onItemClickRef.current(null)
          return
        }

        const modelId = result.fragments.modelId
        const model = fragments.list.get(modelId)
        if (!model) return

        // const modelIdMap: OBC.ModelIdMap = {
        //   [modelId]: new Set([result.localId])
        // }

        const [data] = await model.getItemsData([result.localId])
        onItemClickRef.current(data)
      }
      containerRef.current!.addEventListener('click', handleClick)

      const handleResize = () => {
        world.renderer?.resize()
        world.camera?.updateAspect()
      }
      window.addEventListener('resize', handleResize)

      return { components, world, ifcLoader, handleClick, handleResize, disposeClashMarkers }
    }
    
    const container = containerRef.current

    setupPromiseRef.current = setup().then((result) => {
      console.log('SETUP COMPLETE')
      return result!
    }).catch((err) => {
      console.error('SETUP FAILED:', err)
      throw err
    })

    return () => {
      setupPromiseRef.current?.then(({ components, handleClick, handleResize, disposeClashMarkers }) => {
        container?.removeEventListener('click', handleClick)
        window.removeEventListener('resize', handleResize)
        disposeClashMarkers()
        components.dispose()
      })
    }
  }, [])

  useEffect(() => {
    if (!ifcFile || !setupPromiseRef.current) return

    let cancelled = false

    const load = async () => {
      const { world, ifcLoader, components } = await setupPromiseRef.current!

      if (cancelled) return

      console.log('Loading IFC file:', ifcFile.name)

      const buffer = await ifcFile.arrayBuffer()

      if (cancelled) return

      const data = new Uint8Array(buffer)
      await ifcLoader.load(data, true, ifcFile.name)

      if (cancelled) return

      await world.camera.fitToItems()

      if (cancelled) return

      console.log('IFC model loaded successfully')

      // fetch categories after model fully loaded
      const fragments = components.get(OBC.FragmentsManager)
      const categorySet = new Set<string>()
      for (const [, model] of fragments.list) {
        if (cancelled) return
        const cats = await model.getItemsWithGeometryCategories()
        for (const cat of cats) {
          if (cat) categorySet.add(cat)
        }
      }
      if(!cancelled){
        onCategoriesLoaded?.([...categorySet].sort())
      }
    }

    load().catch(console.error)

    return () => {
      cancelled = true
    }
  }, [ifcFile, onCategoriesLoaded])

  return (
    <div
      ref={containerRef}
      tabIndex={0}
      style={{ width: '100%', height: '100vh', outline: 'none' }}
    />
  )
}