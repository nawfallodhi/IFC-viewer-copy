import { BIMSnapshot, BIMElement } from "@/types/snapshot";

export interface SnapshotDiff {
  added: BIMElement[];
  removed: BIMElement[];
  modified: {
    old: BIMElement;
    new: BIMElement;
  }[];
}

export function diffSnapshots(
  oldSnapshot: BIMSnapshot,
  newSnapshot: BIMSnapshot
): SnapshotDiff {

  const added: BIMElement[] = [];
  const removed: BIMElement[] = [];
  const modified: { old: BIMElement; new: BIMElement }[] = [];

  // Create lookup maps using GUID
  const oldMap = new Map(
    oldSnapshot.elements.map(element => [element.guid, element])
  );

  const newMap = new Map(
    newSnapshot.elements.map(element => [element.guid, element])
  );

  // Find added + modified
  for (const [guid, newElement] of newMap) {

    const oldElement = oldMap.get(guid);

    // Doesn't exist before -> Added
    if (!oldElement) {
      added.push(newElement);
      continue;
    }

    // Exists in both -> Compare
    if (
      JSON.stringify(oldElement.properties) !==
      JSON.stringify(newElement.properties)
    ) {
      modified.push({
        old: oldElement,
        new: newElement
      });
    }
  }

  // Find removed
  for (const [guid, oldElement] of oldMap) {

    if (!newMap.has(guid)) {
      removed.push(oldElement);
    }

  }

  return {
    added,
    removed,
    modified
  };

}