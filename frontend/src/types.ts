export type Brief={topic:string;audience:string;difficulty:string;format:'trivia'|'word';duration:number;prompt_version:'v1'|'v2';constraints?:string;feedback?:string};
export type Question={text:string;options:string[];correct?:number;explanation?:string;source_note?:string};
export type Word={clue:string;scramble:string;hint:string;solution?:string;explanation?:string};
export type Content={title:string;description:string;instructions:string;questions:Question[];words:Word[]};
export type Game={id:string;family_id:string;version:number;created:string;status:string;brief:Brief;content:Content;validation?:{passed:boolean;issues:{category:string;message:string}[]};evaluation?:{score:number|null;scores:Record<string,number>;issues:string[];mode:string};provenance?:{provider:string};review?:Record<string,unknown>;parent_id?:string};
export type Metrics={demo:boolean;sessions:number;counts:Record<string,number>;completion_rate:number|null;start_rate:number|null;skip_rate:number|null;accuracy:number|null;average_duration:number|null;satisfaction:number|null;replay_rate:number|null;abandonment_rate:number|null};
