import type {CSSProperties} from 'react';
const paths:Record<string,React.ReactNode>={
 feed:<><rect x="3" y="3" width="8" height="8" rx="2"/><rect x="13" y="3" width="8" height="8" rx="2"/><rect x="3" y="13" width="8" height="8" rx="2"/><rect x="13" y="13" width="8" height="8" rx="2"/></>,
 chart:<><path d="M4 20h16M7 16v-5m5 5V5m5 11V8"/></>,
 spark:<><path d="m12 2 2.4 7.6L22 12l-7.6 2.4L12 22l-2.4-7.6L2 12l7.6-2.4z"/></>,
 library:<><path d="M4 4h5v16H4zM11 4h5v16h-5zM18 5l3-1 2 15-3 1z"/></>,
 check:<><path d="m5 12 4 4L19 6"/></>,
 pulse:<><path d="M2 12h5l3-8 4 16 3-8h5"/></>,
 sliders:<><path d="M4 7h16M4 17h16"/><circle cx="9" cy="7" r="2"/><circle cx="15" cy="17" r="2"/></>,
 arrow:<><path d="M4 12h15m-6-6 6 6-6 6"/></>,
 chevron:<><path d="m9 5 7 7-7 7"/></>,
 play:<path d="m8 4 13 8-13 8z"/>,
 clock:<><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></>,
 bolt:<path d="m13 2-9 12h7l-1 8 10-13h-7z"/>,
 book:<><path d="M3 5c4-1 7 0 9 2 2-2 5-3 9-2v14c-4-1-7 0-9 2-2-2-5-3-9-2zM12 7v14"/></>,
 flask:<><path d="M9 3h6m-5 0v7L4 19c-1 2 1 2 2 2h12c2 0 3-1 2-3l-6-8V3M7 15h10"/></>,
 layers:<><path d="m12 3 10 5-10 5L2 8zM2 12l10 5 10-5M2 16l10 5 10-5"/></>,
 settings:<><circle cx="12" cy="12" r="4"/><path d="M12 2v3m0 14v3M2 12h3m14 0h3M5 5l2 2m10 10 2 2M5 19l2-2M17 7l2-2"/></>
};
export function Icon({name,size=20,style}:{name:string;size?:number;style?:CSSProperties}){return <svg style={style} width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.7" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">{paths[name]||paths.spark}</svg>}
