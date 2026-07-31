export interface BIMSnapshot {
    projectId: string;
    revision: number;
    createdAt: string;

    elements: BIMElement[];
}

export interface BIMElement {
    guid: string;

    type: string;

    name: string;

    level: string;

    properties: Record<string, unknown>;
}