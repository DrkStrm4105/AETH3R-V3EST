export interface ExplorerEntry {
  name: string;
  path: string;
  kind: 'file' | 'directory';
  size: number;
}

export interface TextDocument {
  path: string;
  text: string;
  revision: string;
}

export interface ExplorerAPI {
  listDirectory: (path: string) => Promise<ExplorerEntry[]>;
  readText: (path: string) => Promise<TextDocument>;
  saveText: (path: string, text: string, revision: string) => Promise<TextDocument>;
  createEntry: (parent: string, name: string, kind: 'file' | 'directory') => Promise<string>;
  renameEntry: (path: string, name: string) => Promise<string>;
  setEditorDirty: (dirty: boolean) => void;
}
