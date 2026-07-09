export type ClashSeverity = 'critical' | 'warning' | 'resolved'

export interface Clash {
    id: string
    title: string
    description: string
    severity: ClashSeverity
    position: {x: number; y:number;z:number}
    suggestedFix: string

    //AI review panel details
    category?: 'geometry' | 'dimension' | 'zoning' | 'occupancy' | 'structure' | 'export_integrity'
    code?: string
    elementRef?: string

}

export const mockClashes: Clash[] = [
  {
    id: 'clash-001',
    title: 'Structural Beam Conflict',
    description: 'Beam intersects with HVAC duct at level 2',
    severity: 'critical',
    position: { x: 5, y: 3, z: 2 },
    suggestedFix: 'Reroute HVAC duct to avoid beam clearance zone',
    category: 'geometry',
    code: 'GEO001',
    elementRef: 'Beam_12'
  },
  {
    id: 'clash-002',
    title: 'Wall Spacing Violation',
    description: 'Wall too close to structural column, minimum clearance not met',
    severity: 'warning',
    position: { x: -3, y: 1, z: 4 },
    suggestedFix: 'Move wall 200mm to maintain required clearance',
    category: 'dimension',
    code: 'DIM001',
    elementRef: 'Wall_24'
  },
  {
    id: 'clash-003',
    title: 'Door Swing Obstruction',
    description: 'Door swing conflicts with adjacent wall',
    severity: 'warning',
    position: { x: 8, y: 0, z: -2 },
    suggestedFix: 'Change door swing direction or reposition door',
    category: 'occupancy',
    code: 'OCC001',
    elementRef: 'Door_15'
  },
  {
    id: 'clash-004',
    title: 'Pipe Routing Conflict',
    description: 'Water pipe intersects electrical conduit',
    severity: 'critical',
    position: { x: -6, y: 2, z: 1 },
    suggestedFix: 'Separate pipe and conduit by minimum 300mm',
    category: 'structure',
    code: 'STR001',
    elementRef: 'Pipe_08'
  },
  {
    id: 'clash-005',
    title: 'Window Geometry Issue',
    description: 'Window frame extends beyond wall boundary',
    severity: 'resolved',
    position: { x: 2, y: 2, z: -5 },
    suggestedFix: 'Already resolved in revision 3',
    category: 'geometry',
    code: 'GEO002',
    elementRef: 'Window_03'
  }
]