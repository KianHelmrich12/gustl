var Q=globalThis,X=Q.ShadowRoot&&(Q.ShadyCSS===void 0||Q.ShadyCSS.nativeShadow)&&"adoptedStyleSheets"in Document.prototype&&"replace"in CSSStyleSheet.prototype,ke=Symbol(),Be=new WeakMap,q=class{constructor(t,e,s){if(this._$cssResult$=!0,s!==ke)throw Error("CSSResult is not constructable. Use `unsafeCSS` or `css` instead.");this.cssText=t,this.t=e}get styleSheet(){let t=this.o,e=this.t;if(X&&t===void 0){let s=e!==void 0&&e.length===1;s&&(t=Be.get(e)),t===void 0&&((this.o=t=new CSSStyleSheet).replaceSync(this.cssText),s&&Be.set(e,t))}return t}toString(){return this.cssText}},We=n=>new q(typeof n=="string"?n:n+"",void 0,ke),k=(n,...t)=>{let e=n.length===1?n[0]:t.reduce((s,i,r)=>s+(a=>{if(a._$cssResult$===!0)return a.cssText;if(typeof a=="number")return a;throw Error("Value passed to 'css' function must be a 'css' function result: "+a+". Use 'unsafeCSS' to pass non-literal values, but take care to ensure page security.")})(i)+n[r+1],n[0]);return new q(e,n,ke)},Fe=(n,t)=>{if(X)n.adoptedStyleSheets=t.map(e=>e instanceof CSSStyleSheet?e:e.styleSheet);else for(let e of t){let s=document.createElement("style"),i=Q.litNonce;i!==void 0&&s.setAttribute("nonce",i),s.textContent=e.cssText,n.appendChild(s)}},Ae=X?n=>n:n=>n instanceof CSSStyleSheet?(t=>{let e="";for(let s of t.cssRules)e+=s.cssText;return We(e)})(n):n;var{is:gt,defineProperty:ft,getOwnPropertyDescriptor:vt,getOwnPropertyNames:bt,getOwnPropertySymbols:$t,getPrototypeOf:yt}=Object,ee=globalThis,Ve=ee.trustedTypes,wt=Ve?Ve.emptyScript:"",xt=ee.reactiveElementPolyfillSupport,K=(n,t)=>n,Ee={toAttribute(n,t){switch(t){case Boolean:n=n?wt:null;break;case Object:case Array:n=n==null?n:JSON.stringify(n)}return n},fromAttribute(n,t){let e=n;switch(t){case Boolean:e=n!==null;break;case Number:e=n===null?null:Number(n);break;case Object:case Array:try{e=JSON.parse(n)}catch{e=null}}return e}},qe=(n,t)=>!gt(n,t),je={attribute:!0,type:String,converter:Ee,reflect:!1,useDefault:!1,hasChanged:qe};Symbol.metadata??=Symbol("metadata"),ee.litPropertyMetadata??=new WeakMap;var E=class extends HTMLElement{static addInitializer(t){this._$Ei(),(this.l??=[]).push(t)}static get observedAttributes(){return this.finalize(),this._$Eh&&[...this._$Eh.keys()]}static createProperty(t,e=je){if(e.state&&(e.attribute=!1),this._$Ei(),this.prototype.hasOwnProperty(t)&&((e=Object.create(e)).wrapped=!0),this.elementProperties.set(t,e),!e.noAccessor){let s=Symbol(),i=this.getPropertyDescriptor(t,s,e);i!==void 0&&ft(this.prototype,t,i)}}static getPropertyDescriptor(t,e,s){let{get:i,set:r}=vt(this.prototype,t)??{get(){return this[e]},set(a){this[e]=a}};return{get:i,set(a){let d=i?.call(this);r?.call(this,a),this.requestUpdate(t,d,s)},configurable:!0,enumerable:!0}}static getPropertyOptions(t){return this.elementProperties.get(t)??je}static _$Ei(){if(this.hasOwnProperty(K("elementProperties")))return;let t=yt(this);t.finalize(),t.l!==void 0&&(this.l=[...t.l]),this.elementProperties=new Map(t.elementProperties)}static finalize(){if(this.hasOwnProperty(K("finalized")))return;if(this.finalized=!0,this._$Ei(),this.hasOwnProperty(K("properties"))){let e=this.properties,s=[...bt(e),...$t(e)];for(let i of s)this.createProperty(i,e[i])}let t=this[Symbol.metadata];if(t!==null){let e=litPropertyMetadata.get(t);if(e!==void 0)for(let[s,i]of e)this.elementProperties.set(s,i)}this._$Eh=new Map;for(let[e,s]of this.elementProperties){let i=this._$Eu(e,s);i!==void 0&&this._$Eh.set(i,e)}this.elementStyles=this.finalizeStyles(this.styles)}static finalizeStyles(t){let e=[];if(Array.isArray(t)){let s=new Set(t.flat(1/0).reverse());for(let i of s)e.unshift(Ae(i))}else t!==void 0&&e.push(Ae(t));return e}static _$Eu(t,e){let s=e.attribute;return s===!1?void 0:typeof s=="string"?s:typeof t=="string"?t.toLowerCase():void 0}constructor(){super(),this._$Ep=void 0,this.isUpdatePending=!1,this.hasUpdated=!1,this._$Em=null,this._$Ev()}_$Ev(){this._$ES=new Promise(t=>this.enableUpdating=t),this._$AL=new Map,this._$E_(),this.requestUpdate(),this.constructor.l?.forEach(t=>t(this))}addController(t){(this._$EO??=new Set).add(t),this.renderRoot!==void 0&&this.isConnected&&t.hostConnected?.()}removeController(t){this._$EO?.delete(t)}_$E_(){let t=new Map,e=this.constructor.elementProperties;for(let s of e.keys())this.hasOwnProperty(s)&&(t.set(s,this[s]),delete this[s]);t.size>0&&(this._$Ep=t)}createRenderRoot(){let t=this.shadowRoot??this.attachShadow(this.constructor.shadowRootOptions);return Fe(t,this.constructor.elementStyles),t}connectedCallback(){this.renderRoot??=this.createRenderRoot(),this.enableUpdating(!0),this._$EO?.forEach(t=>t.hostConnected?.())}enableUpdating(t){}disconnectedCallback(){this._$EO?.forEach(t=>t.hostDisconnected?.())}attributeChangedCallback(t,e,s){this._$AK(t,s)}_$ET(t,e){let s=this.constructor.elementProperties.get(t),i=this.constructor._$Eu(t,s);if(i!==void 0&&s.reflect===!0){let r=(s.converter?.toAttribute!==void 0?s.converter:Ee).toAttribute(e,s.type);this._$Em=t,r==null?this.removeAttribute(i):this.setAttribute(i,r),this._$Em=null}}_$AK(t,e){let s=this.constructor,i=s._$Eh.get(t);if(i!==void 0&&this._$Em!==i){let r=s.getPropertyOptions(i),a=typeof r.converter=="function"?{fromAttribute:r.converter}:r.converter?.fromAttribute!==void 0?r.converter:Ee;this._$Em=i;let d=a.fromAttribute(e,r.type);this[i]=d??this._$Ej?.get(i)??d,this._$Em=null}}requestUpdate(t,e,s,i=!1,r){if(t!==void 0){let a=this.constructor;if(i===!1&&(r=this[t]),s??=a.getPropertyOptions(t),!((s.hasChanged??qe)(r,e)||s.useDefault&&s.reflect&&r===this._$Ej?.get(t)&&!this.hasAttribute(a._$Eu(t,s))))return;this.C(t,e,s)}this.isUpdatePending===!1&&(this._$ES=this._$EP())}C(t,e,{useDefault:s,reflect:i,wrapped:r},a){s&&!(this._$Ej??=new Map).has(t)&&(this._$Ej.set(t,a??e??this[t]),r!==!0||a!==void 0)||(this._$AL.has(t)||(this.hasUpdated||s||(e=void 0),this._$AL.set(t,e)),i===!0&&this._$Em!==t&&(this._$Eq??=new Set).add(t))}async _$EP(){this.isUpdatePending=!0;try{await this._$ES}catch(e){Promise.reject(e)}let t=this.scheduleUpdate();return t!=null&&await t,!this.isUpdatePending}scheduleUpdate(){return this.performUpdate()}performUpdate(){if(!this.isUpdatePending)return;if(!this.hasUpdated){if(this.renderRoot??=this.createRenderRoot(),this._$Ep){for(let[i,r]of this._$Ep)this[i]=r;this._$Ep=void 0}let s=this.constructor.elementProperties;if(s.size>0)for(let[i,r]of s){let{wrapped:a}=r,d=this[i];a!==!0||this._$AL.has(i)||d===void 0||this.C(i,void 0,r,d)}}let t=!1,e=this._$AL;try{t=this.shouldUpdate(e),t?(this.willUpdate(e),this._$EO?.forEach(s=>s.hostUpdate?.()),this.update(e)):this._$EM()}catch(s){throw t=!1,this._$EM(),s}t&&this._$AE(e)}willUpdate(t){}_$AE(t){this._$EO?.forEach(e=>e.hostUpdated?.()),this.hasUpdated||(this.hasUpdated=!0,this.firstUpdated(t)),this.updated(t)}_$EM(){this._$AL=new Map,this.isUpdatePending=!1}get updateComplete(){return this.getUpdateComplete()}getUpdateComplete(){return this._$ES}shouldUpdate(t){return!0}update(t){this._$Eq&&=this._$Eq.forEach(e=>this._$ET(e,this[e])),this._$EM()}updated(t){}firstUpdated(t){}};E.elementStyles=[],E.shadowRootOptions={mode:"open"},E[K("elementProperties")]=new Map,E[K("finalized")]=new Map,xt?.({ReactiveElement:E}),(ee.reactiveElementVersions??=[]).push("2.1.2");var Te=globalThis,Ke=n=>n,te=Te.trustedTypes,Ge=te?te.createPolicy("lit-html",{createHTML:n=>n}):void 0,Ce="$lit$",S=`lit$${Math.random().toFixed(9).slice(2)}$`,Pe="?"+S,kt=`<${Pe}>`,H=document,Z=()=>H.createComment(""),Y=n=>n===null||typeof n!="object"&&typeof n!="function",Re=Array.isArray,et=n=>Re(n)||typeof n?.[Symbol.iterator]=="function",Se=`[ 	
\f\r]`,G=/<(?:(!--|\/[^a-zA-Z])|(\/?[a-zA-Z][^>\s]*)|(\/?$))/g,Ze=/-->/g,Ye=/>/g,D=RegExp(`>|${Se}(?:([^\\s"'>=/]+)(${Se}*=${Se}*(?:[^ 	
\f\r"'\`<>=]|("|')|))|$)`,"g"),Je=/'/g,Qe=/"/g,tt=/^(?:script|style|textarea|title)$/i,Me=n=>(t,...e)=>({_$litType$:n,strings:t,values:e}),o=Me(1),Ut=Me(2),Bt=Me(3),w=Symbol.for("lit-noChange"),c=Symbol.for("lit-nothing"),Xe=new WeakMap,z=H.createTreeWalker(H,129);function st(n,t){if(!Re(n)||!n.hasOwnProperty("raw"))throw Error("invalid template strings array");return Ge!==void 0?Ge.createHTML(t):t}var it=(n,t)=>{let e=n.length-1,s=[],i,r=t===2?"<svg>":t===3?"<math>":"",a=G;for(let d=0;d<e;d++){let l=n[d],h,p,u=-1,_=0;for(;_<l.length&&(a.lastIndex=_,p=a.exec(l),p!==null);)_=a.lastIndex,a===G?p[1]==="!--"?a=Ze:p[1]!==void 0?a=Ye:p[2]!==void 0?(tt.test(p[2])&&(i=RegExp("</"+p[2],"g")),a=D):p[3]!==void 0&&(a=D):a===D?p[0]===">"?(a=i??G,u=-1):p[1]===void 0?u=-2:(u=a.lastIndex-p[2].length,h=p[1],a=p[3]===void 0?D:p[3]==='"'?Qe:Je):a===Qe||a===Je?a=D:a===Ze||a===Ye?a=G:(a=D,i=void 0);let m=a===D&&n[d+1].startsWith("/>")?" ":"";r+=a===G?l+kt:u>=0?(s.push(h),l.slice(0,u)+Ce+l.slice(u)+S+m):l+S+(u===-2?d:m)}return[st(n,r+(n[e]||"<?>")+(t===2?"</svg>":t===3?"</math>":"")),s]},J=class n{constructor({strings:t,_$litType$:e},s){let i;this.parts=[];let r=0,a=0,d=t.length-1,l=this.parts,[h,p]=it(t,e);if(this.el=n.createElement(h,s),z.currentNode=this.el.content,e===2||e===3){let u=this.el.content.firstChild;u.replaceWith(...u.childNodes)}for(;(i=z.nextNode())!==null&&l.length<d;){if(i.nodeType===1){if(i.hasAttributes())for(let u of i.getAttributeNames())if(u.endsWith(Ce)){let _=p[a++],m=i.getAttribute(u).split(S),f=/([.?@])?(.*)/.exec(_);l.push({type:1,index:r,name:f[2],strings:m,ctor:f[1]==="."?ie:f[1]==="?"?ne:f[1]==="@"?re:O}),i.removeAttribute(u)}else u.startsWith(S)&&(l.push({type:6,index:r}),i.removeAttribute(u));if(tt.test(i.tagName)){let u=i.textContent.split(S),_=u.length-1;if(_>0){i.textContent=te?te.emptyScript:"";for(let m=0;m<_;m++)i.append(u[m],Z()),z.nextNode(),l.push({type:2,index:++r});i.append(u[_],Z())}}}else if(i.nodeType===8)if(i.data===Pe)l.push({type:2,index:r});else{let u=-1;for(;(u=i.data.indexOf(S,u+1))!==-1;)l.push({type:7,index:r}),u+=S.length-1}r++}}static createElement(t,e){let s=H.createElement("template");return s.innerHTML=t,s}};function L(n,t,e=n,s){if(t===w)return t;let i=s!==void 0?e._$Co?.[s]:e._$Cl,r=Y(t)?void 0:t._$litDirective$;return i?.constructor!==r&&(i?._$AO?.(!1),r===void 0?i=void 0:(i=new r(n),i._$AT(n,e,s)),s!==void 0?(e._$Co??=[])[s]=i:e._$Cl=i),i!==void 0&&(t=L(n,i._$AS(n,t.values),i,s)),t}var se=class{constructor(t,e){this._$AV=[],this._$AN=void 0,this._$AD=t,this._$AM=e}get parentNode(){return this._$AM.parentNode}get _$AU(){return this._$AM._$AU}u(t){let{el:{content:e},parts:s}=this._$AD,i=(t?.creationScope??H).importNode(e,!0);z.currentNode=i;let r=z.nextNode(),a=0,d=0,l=s[0];for(;l!==void 0;){if(a===l.index){let h;l.type===2?h=new B(r,r.nextSibling,this,t):l.type===1?h=new l.ctor(r,l.name,l.strings,this,t):l.type===6&&(h=new ae(r,this,t)),this._$AV.push(h),l=s[++d]}a!==l?.index&&(r=z.nextNode(),a++)}return z.currentNode=H,i}p(t){let e=0;for(let s of this._$AV)s!==void 0&&(s.strings!==void 0?(s._$AI(t,s,e),e+=s.strings.length-2):s._$AI(t[e])),e++}},B=class n{get _$AU(){return this._$AM?._$AU??this._$Cv}constructor(t,e,s,i){this.type=2,this._$AH=c,this._$AN=void 0,this._$AA=t,this._$AB=e,this._$AM=s,this.options=i,this._$Cv=i?.isConnected??!0}get parentNode(){let t=this._$AA.parentNode,e=this._$AM;return e!==void 0&&t?.nodeType===11&&(t=e.parentNode),t}get startNode(){return this._$AA}get endNode(){return this._$AB}_$AI(t,e=this){t=L(this,t,e),Y(t)?t===c||t==null||t===""?(this._$AH!==c&&this._$AR(),this._$AH=c):t!==this._$AH&&t!==w&&this._(t):t._$litType$!==void 0?this.$(t):t.nodeType!==void 0?this.T(t):et(t)?this.k(t):this._(t)}O(t){return this._$AA.parentNode.insertBefore(t,this._$AB)}T(t){this._$AH!==t&&(this._$AR(),this._$AH=this.O(t))}_(t){this._$AH!==c&&Y(this._$AH)?this._$AA.nextSibling.data=t:this.T(H.createTextNode(t)),this._$AH=t}$(t){let{values:e,_$litType$:s}=t,i=typeof s=="number"?this._$AC(t):(s.el===void 0&&(s.el=J.createElement(st(s.h,s.h[0]),this.options)),s);if(this._$AH?._$AD===i)this._$AH.p(e);else{let r=new se(i,this),a=r.u(this.options);r.p(e),this.T(a),this._$AH=r}}_$AC(t){let e=Xe.get(t.strings);return e===void 0&&Xe.set(t.strings,e=new J(t)),e}k(t){Re(this._$AH)||(this._$AH=[],this._$AR());let e=this._$AH,s,i=0;for(let r of t)i===e.length?e.push(s=new n(this.O(Z()),this.O(Z()),this,this.options)):s=e[i],s._$AI(r),i++;i<e.length&&(this._$AR(s&&s._$AB.nextSibling,i),e.length=i)}_$AR(t=this._$AA.nextSibling,e){for(this._$AP?.(!1,!0,e);t!==this._$AB;){let s=Ke(t).nextSibling;Ke(t).remove(),t=s}}setConnected(t){this._$AM===void 0&&(this._$Cv=t,this._$AP?.(t))}},O=class{get tagName(){return this.element.tagName}get _$AU(){return this._$AM._$AU}constructor(t,e,s,i,r){this.type=1,this._$AH=c,this._$AN=void 0,this.element=t,this.name=e,this._$AM=i,this.options=r,s.length>2||s[0]!==""||s[1]!==""?(this._$AH=Array(s.length-1).fill(new String),this.strings=s):this._$AH=c}_$AI(t,e=this,s,i){let r=this.strings,a=!1;if(r===void 0)t=L(this,t,e,0),a=!Y(t)||t!==this._$AH&&t!==w,a&&(this._$AH=t);else{let d=t,l,h;for(t=r[0],l=0;l<r.length-1;l++)h=L(this,d[s+l],e,l),h===w&&(h=this._$AH[l]),a||=!Y(h)||h!==this._$AH[l],h===c?t=c:t!==c&&(t+=(h??"")+r[l+1]),this._$AH[l]=h}a&&!i&&this.j(t)}j(t){t===c?this.element.removeAttribute(this.name):this.element.setAttribute(this.name,t??"")}},ie=class extends O{constructor(){super(...arguments),this.type=3}j(t){this.element[this.name]=t===c?void 0:t}},ne=class extends O{constructor(){super(...arguments),this.type=4}j(t){this.element.toggleAttribute(this.name,!!t&&t!==c)}},re=class extends O{constructor(t,e,s,i,r){super(t,e,s,i,r),this.type=5}_$AI(t,e=this){if((t=L(this,t,e,0)??c)===w)return;let s=this._$AH,i=t===c&&s!==c||t.capture!==s.capture||t.once!==s.once||t.passive!==s.passive,r=t!==c&&(s===c||i);i&&this.element.removeEventListener(this.name,this,s),r&&this.element.addEventListener(this.name,this,t),this._$AH=t}handleEvent(t){typeof this._$AH=="function"?this._$AH.call(this.options?.host??this.element,t):this._$AH.handleEvent(t)}},ae=class{constructor(t,e,s){this.element=t,this.type=6,this._$AN=void 0,this._$AM=e,this.options=s}get _$AU(){return this._$AM._$AU}_$AI(t){L(this,t)}},nt={M:Ce,P:S,A:Pe,C:1,L:it,R:se,D:et,V:L,I:B,H:O,N:ne,U:re,B:ie,F:ae},At=Te.litHtmlPolyfillSupport;At?.(J,B),(Te.litHtmlVersions??=[]).push("3.3.3");var rt=(n,t,e)=>{let s=e?.renderBefore??t,i=s._$litPart$;if(i===void 0){let r=e?.renderBefore??null;s._$litPart$=i=new B(t.insertBefore(Z(),r),r,void 0,e??{})}return i._$AI(n),i};var De=globalThis,x=class extends E{constructor(){super(...arguments),this.renderOptions={host:this},this._$Do=void 0}createRenderRoot(){let t=super.createRenderRoot();return this.renderOptions.renderBefore??=t.firstChild,t}update(t){let e=this.render();this.hasUpdated||(this.renderOptions.isConnected=this.isConnected),super.update(t),this._$Do=rt(e,this.renderRoot,this.renderOptions)}connectedCallback(){super.connectedCallback(),this._$Do?.setConnected(!0)}disconnectedCallback(){super.disconnectedCallback(),this._$Do?.setConnected(!1)}render(){return w}};x._$litElement$=!0,x.finalized=!0,De.litElementHydrateSupport?.({LitElement:x});var Et=De.litElementPolyfillSupport;Et?.({LitElement:x});(De.litElementVersions??=[]).push("4.2.2");var St="gustl";function b(n){let t=e=>String(e).padStart(2,"0");return`${n.getFullYear()}-${t(n.getMonth()+1)}-${t(n.getDate())}`}function P(n,t){let e=new Date(n);return e.setDate(e.getDate()+t),e}function T(n){let[t,e,s]=n.split("-").map(Number);return new Date(t,e-1,s)}function y(n,t=new Date){let e=n?.config?.time_zone;if(e)try{let s=new Intl.DateTimeFormat("en-US",{timeZone:e,year:"numeric",month:"numeric",day:"numeric"}).formatToParts(t),i=a=>Number(s.find(d=>d.type===a)?.value),r=new Date(i("year"),i("month")-1,i("day"));if(!Number.isNaN(r.getTime()))return r}catch{}return new Date(t.getFullYear(),t.getMonth(),t.getDate())}function ze(n,t){let e=s=>Date.UTC(s.getFullYear(),s.getMonth(),s.getDate());return Math.round((e(t)-e(n))/864e5)}var oe=(n,t,e=7)=>n.callWS({type:"gustl/overview",start_date:t,days:e}),at=(n,t,e)=>n.callWS({type:"gustl/recipe",recipe_id:t,...e?{servings:e}:{}});async function v(n,t,e={},s=!0){return(await n.callService(St,t,e,void 0,!1,s))?.response}function le(n,t){return n.connection.subscribeMessage(e=>t(e.changed),{type:"gustl/subscribe"})}function ce(n,t,e){let s=[];return n.connection.subscribeMessage(i=>{i.type==="timers"?s=i.timers:i.event_type==="removed"?s=s.filter(r=>r.timer_id!==i.timer.timer_id):s=[...s.filter(r=>r.timer_id!==i.timer.timer_id),i.timer],e(s)},{type:"timer_list/item/subscribe",entity_id:t})}function de(n,t=Date.now()){return n.status==="active"&&n.finishes_at?Math.max(0,(Date.parse(n.finishes_at)-t)/1e3):n.status==="paused"&&n.paused_remaining!==null?n.paused_remaining:0}function he(n){let t=Math.ceil(n),e=Math.floor(t/3600),s=Math.floor(t%3600/60),i=t%60,r=String(s).padStart(e?2:1,"0");return`${e?`${e}:`:""}${r}:${String(i).padStart(2,"0")}`}function $(n){return n&&typeof n=="object"&&"message"in n?String(n.message):String(n)}var Tt={week:"Woche",recipes:"Rezepte",cooking:"Kochen",breakfast:"Fr\xFChst\xFCck",lunch:"Mittagessen",dinner:"Abendessen",previous_week:"Vorherige Woche",next_week:"N\xE4chste Woche",today:"Heute",tomorrow:"Morgen",yesterday:"Gestern",plan_week:"Woche planen",wishes:"W\xFCnsche (optional), z. B. \u201Emehr Fisch, Freitag Pizza\u201C",replan:"Geplante Mahlzeiten ersetzen",plan:"Planen",planning:"Plane \u2026",shopping_list:"Einkaufsliste erzeugen",shopping_done:"Einkaufsliste erstellt: {n} Eintr\xE4ge",planned:"{n} Mahlzeiten geplant",unfilled:"{n} Mahlzeiten konnten nicht geplant werden.",add_meal:"Mahlzeit hinzuf\xFCgen",choose_recipe:"Rezept w\xE4hlen",or_free_text:"\u2026 oder Freitext",save:"Speichern",cancel:"Abbrechen",remove:"Entfernen",cook:"Kochen",leftovers:"Reste",cook_double:"doppelt",cooked:"gekocht",search:"Suchen",no_recipes:"Noch keine Rezepte. Importiere eins \xFCber eine URL, aus Text oder lege es selbst an.",import:"Importieren",import_hint:"Rezept-URL oder Rezepttext",importing:"Importiere \u2026",new_recipe:"Neues Rezept",name:"Name",servings:"Portionen",ingredients:"Zutaten",ingredients_hint:"Eine Zutat pro Zeile, z. B. \u201E200 g Mehl\u201C",steps:"Zubereitung",steps_hint:"Ein Schritt pro Zeile",total_minutes:"Gesamtzeit (Minuten)",tags:"Schlagw\xF6rter (mit Komma getrennt)",delete:"L\xF6schen",delete_confirm:"Rezept \u201E{name}\u201C l\xF6schen?",back:"Zur\xFCck",minutes:"{n} Min.",hours:"{n} Std.",seconds:"{n} Sek.",source:"Quelle",start_cooking:"Kochen starten",not_cooking:"Gerade wird nichts gekocht.",todays_meals:"Heute geplant",step_of:"Schritt {n} von {total}",previous:"Zur\xFCck",next:"Weiter",start_timer:"Timer {time}",finish:"Fertig",stop:"Abbrechen",timers:"Timer",expiring:"Bald ablaufend",ago_never:"noch nie gekocht",error:"Fehler",next_meal:"N\xE4chste Mahlzeit",nothing_planned:"Nichts geplant",card_days:"Tage",ask:"Was koche ich?",shopping:"Einkaufen",ask_placeholder:"Frag die KI, z. B. \u201EWas kann ich mit Zucchini und Feta kochen?\u201C",send:"Fragen",thinking:"Denke nach \u2026",chat_hint:"Antwortet \xFCber den Assistenten deiner bevorzugten Assist-Pipeline (Einstellungen \u2192 Sprachassistenten). Damit er Gustls Rezepte, Plan, Vorrat und Einkaufsliste kennt, w\xE4hle beim Assistenten unter \u201EKI-Tools\u201C die \u201EGer\xE4testeuerung\u201C.",assistant:"Assistent",new_chat:"Neues Gespr\xE4ch",suggestions:"Vorschl\xE4ge",suggest:"Vorschl\xE4ge holen",use_pantry:"aus dem Vorrat",at_hand:"Was da ist (leer = Vorrat)",at_hand_used:"Vorhanden",from_recipes:"Aus deinen Rezepten",ideas:"Neue Ideen",no_suggestions:"Keine passenden Rezepte gefunden.",no_ai_ideas:"F\xFCr neue Ideen eine AI-Task-Entit\xE4t einrichten.",uses:"nutzt",missing:"fehlt",nothing_missing:"alles da",add_missing:"Fehlendes einkaufen",save_recipe:"Als Rezept speichern",plan_today:"Heute planen",added:"{n} Eintr\xE4ge auf die Einkaufsliste gesetzt",saved:"Rezept gespeichert",show_recipe:"Rezept anzeigen",shopping_empty:"Die Einkaufsliste ist leer.",add_item:"Eintrag hinzuf\xFCgen, z. B. \u201E2 l Milch\u201C",add:"Hinzuf\xFCgen",clear_done:"Erledigte entfernen",done_items:"Erledigt",prompt_today:"Was kann ich heute kochen?",prompt_tomorrow:"Was fehlt f\xFCr morgen?",prompt_quick:"Plane etwas Schnelles f\xFCr heute",chat_empty:"Frag nach Rezepten, deinem Plan oder der Einkaufsliste \u2013 tippe eine Frage, w\xE4hle ein Beispiel oder sprich mit dem Mikrofon.",chat_how:"So funktioniert der Chat",builtin_agent_hint:"Der eingebaute Assistent von Home Assistant versteht nur feste Befehle wie \u201ESetze Milch auf die Einkaufsliste\u201C. F\xFCr Fragen zu Rezepten und Plan w\xE4hle einen Assistenten mit KI (Einstellungen \u2192 Sprachassistenten).",voice:"Sprechen",voice_hint:"Tipp aufs Mikrofon und sprich, z. B. \u201EWas kann ich heute kochen?\u201C",close:"Schlie\xDFen",sections:"Bereiche",week_empty:"F\xFCr diese Woche ist noch nichts geplant.",week_empty_hint:"Lass Gustl die Woche aus deinen Rezepten planen oder tippe bei einem Tag auf \u201E+\u201C.",recipes_first:"Lege zuerst ein paar Rezepte an \u2013 dann kann Gustl die Woche f\xFCr dich planen.",add_recipe:"Rezept hinzuf\xFCgen",get_ideas:"Ideen holen",picker_search:"Rezept suchen oder Gericht eintippen",use_text:"\u201E{text}\u201C eintragen",no_match:"Kein Rezept gefunden.",shopping_from_plan:"Aus dem Plan erzeugen",shopping_empty_hint:"Trag selbst etwas ein oder lass Gustl die Zutaten der geplanten Mahlzeiten der n\xE4chsten 7 Tage eintragen.",cook_hint:"Starte eine geplante Mahlzeit oder w\xE4hle ein Rezept und tippe auf \u201EKochen starten\u201C.",choose_recipe_to_cook:"Rezept ausw\xE4hlen",pause:"Pausieren",resume:"Fortsetzen",cancel_timer:"Timer abbrechen",fewer_servings:"Weniger Portionen",more_servings:"Mehr Portionen",aisle_produce:"Obst & Gem\xFCse",aisle_bakery:"Brot & Backwaren",aisle_dairy:"Milchprodukte & Eier",aisle_meat_fish:"Fleisch & Fisch",aisle_frozen:"Tiefk\xFChl",aisle_dry_goods:"Nudeln, Reis & Mehl",aisle_spices:"Gew\xFCrze & \xD6l",aisle_canned:"Konserven",aisle_beverages:"Getr\xE4nke",aisle_household:"Haushalt",aisle_other:"Sonstiges"},Ct={week:"Week",recipes:"Recipes",cooking:"Cooking",breakfast:"Breakfast",lunch:"Lunch",dinner:"Dinner",previous_week:"Previous week",next_week:"Next week",today:"Today",tomorrow:"Tomorrow",yesterday:"Yesterday",plan_week:"Plan week",wishes:'Wishes (optional), e.g. "more fish, pizza on Friday"',replan:"Replace planned meals",plan:"Plan",planning:"Planning \u2026",shopping_list:"Generate shopping list",shopping_done:"Shopping list created: {n} items",planned:"{n} meals planned",unfilled:"{n} meals could not be planned.",add_meal:"Add meal",choose_recipe:"Choose recipe",or_free_text:"\u2026 or free text",save:"Save",cancel:"Cancel",remove:"Remove",cook:"Cook",leftovers:"Leftovers",cook_double:"double",cooked:"cooked",search:"Search",no_recipes:"No recipes yet. Import one from a URL or text, or create it yourself.",import:"Import",import_hint:"Recipe URL or recipe text",importing:"Importing \u2026",new_recipe:"New recipe",name:"Name",servings:"Servings",ingredients:"Ingredients",ingredients_hint:'One ingredient per line, e.g. "200 g flour"',steps:"Preparation",steps_hint:"One step per line",total_minutes:"Total time (minutes)",tags:"Tags (comma separated)",delete:"Delete",delete_confirm:'Delete the recipe "{name}"?',back:"Back",minutes:"{n} min",hours:"{n} h",seconds:"{n} s",source:"Source",start_cooking:"Start cooking",not_cooking:"Nothing is being cooked.",todays_meals:"Planned today",step_of:"Step {n} of {total}",previous:"Back",next:"Next",start_timer:"Timer {time}",finish:"Done",stop:"Cancel",timers:"Timers",expiring:"Expiring soon",ago_never:"never cooked",error:"Error",next_meal:"Next meal",nothing_planned:"Nothing planned",card_days:"Days",ask:"What to cook?",shopping:"Shopping",ask_placeholder:'Ask the AI, e.g. "What can I cook with zucchini and feta?"',send:"Ask",thinking:"Thinking \u2026",chat_hint:`Answered by the agent of your preferred Assist pipeline (Settings \u2192 Voice assistants). For it to know Gustl's recipes, plan, pantry and shopping list, select "Device control" under "AI tools" for that agent.`,assistant:"Assistant",new_chat:"New conversation",suggestions:"Suggestions",suggest:"Get suggestions",use_pantry:"from the pantry",at_hand:"What you have (empty = pantry)",at_hand_used:"On hand",from_recipes:"From your recipes",ideas:"New ideas",no_suggestions:"No matching recipes found.",no_ai_ideas:"Set up an AI task entity for new ideas.",uses:"uses",missing:"missing",nothing_missing:"nothing missing",add_missing:"Buy what is missing",save_recipe:"Save as recipe",plan_today:"Plan for today",added:"{n} items added to the shopping list",saved:"Recipe saved",show_recipe:"Show recipe",shopping_empty:"The shopping list is empty.",add_item:'Add an item, e.g. "2 l milk"',add:"Add",clear_done:"Remove checked items",done_items:"Done",prompt_today:"What can I cook today?",prompt_tomorrow:"What is missing for tomorrow?",prompt_quick:"Plan something quick for today",chat_empty:"Ask about recipes, your plan or the shopping list \u2013 type a question, pick an example or speak with the microphone.",chat_how:"How the chat works",builtin_agent_hint:`Home Assistant's built-in assistant only understands fixed commands such as "Add milk to my shopping list". For questions about recipes and the plan, choose an assistant with AI (Settings \u2192 Voice assistants).`,voice:"Speak",voice_hint:'Tap the microphone and speak, e.g. "What can I cook today?"',close:"Close",sections:"Sections",week_empty:"Nothing is planned for this week yet.",week_empty_hint:'Let Gustl plan the week from your recipes or tap "+" on a day.',recipes_first:"Add a few recipes first \u2013 then Gustl can plan the week for you.",add_recipe:"Add recipe",get_ideas:"Get ideas",picker_search:"Search a recipe or type a dish",use_text:'Enter "{text}"',no_match:"No recipe found.",shopping_from_plan:"Create from the plan",shopping_empty_hint:"Add something yourself or let Gustl add the ingredients of the meals planned for the next 7 days.",cook_hint:'Start a planned meal or choose a recipe and tap "Start cooking".',choose_recipe_to_cook:"Choose a recipe",pause:"Pause",resume:"Resume",cancel_timer:"Cancel timer",fewer_servings:"Fewer servings",more_servings:"More servings",aisle_produce:"Fruit & vegetables",aisle_bakery:"Bread & bakery",aisle_dairy:"Dairy & eggs",aisle_meat_fish:"Meat & fish",aisle_frozen:"Frozen",aisle_dry_goods:"Pasta, rice & flour",aisle_spices:"Spices & oil",aisle_canned:"Canned food",aisle_beverages:"Drinks",aisle_household:"Household",aisle_other:"Other"};function pe(n){return n?.locale?.language||n?.language||"en"}function g(n){let t=n?.language?.startsWith("de")?Tt:Ct;return(e,s={})=>t[e].replace(/\{(\w+)\}/g,(i,r)=>String(s[r]??""))}function I(n,t,e="short"){return t.toLocaleDateString(pe(n),{weekday:e,day:"numeric",month:"numeric"})}function He(n,t,e,s="short"){let i=g(n),r=ze(e,t);return r===0?i("today"):r===1?i("tomorrow"):r===-1?i("yesterday"):I(n,t,s)}function N(n,t){return U(n,t*60)}function U(n,t){let e=g(n),s=Math.max(0,Math.round(t)),i=Math.floor(s/3600),r=Math.floor(s%3600/60),a=s%60,d=[];return i&&d.push(e("hours",{n:i})),r&&d.push(e("minutes",{n:r})),a&&!i&&d.push(e("seconds",{n:a})),d.join(" ")||e("minutes",{n:0})}function ot(n,t){let[e,s]=t.split(":").map(Number);return Number.isNaN(e)||Number.isNaN(s)?t:new Date(2e3,0,1,e,s).toLocaleTimeString(pe(n),{hour:"numeric",minute:"2-digit"})}function lt(n,t,e){let s=ze(e,t);return Math.abs(s)<=1?He(n,t,e).toLocaleLowerCase(pe(n)):s>1&&s<7?I(n,t):t.toLocaleDateString(pe(n),{day:"numeric",month:"numeric",year:"numeric"})}var R=k`
  :host {
    color: var(--primary-text-color);
    font-family: var(--ha-font-family-body, Roboto, sans-serif);
  }
  button {
    font: inherit;
    cursor: pointer;
    border-radius: 18px;
    border: 1px solid var(--divider-color);
    background: var(--card-background-color);
    color: var(--primary-text-color);
    padding: 6px 14px;
    display: inline-flex;
    align-items: center;
    gap: 6px;
  }
  button.primary {
    background: var(--primary-color);
    color: var(--text-primary-color, #fff);
    border-color: var(--primary-color);
  }
  button.flat {
    border: none;
    background: none;
    padding: 4px 8px;
  }
  button.icon {
    justify-content: center;
    padding: 6px;
    min-width: 40px;
  }
  button:focus-visible,
  a:focus-visible,
  summary:focus-visible {
    outline: 2px solid var(--primary-color);
    outline-offset: 2px;
  }
  button:disabled {
    opacity: 0.5;
    cursor: default;
  }
  input,
  textarea,
  select {
    font: inherit;
    color: var(--primary-text-color);
    background: var(--input-fill-color, var(--secondary-background-color));
    border: 1px solid var(--divider-color);
    border-radius: 8px;
    padding: 8px 10px;
    box-sizing: border-box;
  }
  textarea {
    width: 100%;
    min-height: 120px;
  }
  .card {
    background: var(--ha-card-background, var(--card-background-color));
    border-radius: var(--ha-card-border-radius, 12px);
    border: var(--ha-card-border-width, 1px) solid
      var(--ha-card-border-color, var(--divider-color));
    padding: 16px;
  }
  .muted {
    color: var(--secondary-text-color);
  }
  .row {
    display: flex;
    gap: 8px;
    align-items: center;
    flex-wrap: wrap;
  }
  .grow {
    flex: 1;
  }
  .chip {
    font-size: 0.8em;
    border-radius: 10px;
    padding: 1px 8px;
    background: var(--secondary-background-color);
    color: var(--secondary-text-color);
  }
  .error {
    color: var(--error-color);
  }
  ha-icon {
    --mdc-icon-size: 20px;
  }
  /* Touch screens: every control at least 44 px, the size a finger can hit. */
  @media (pointer: coarse) {
    button,
    input:not([type="checkbox"]),
    select {
      min-height: 44px;
    }
    button.flat,
    button.icon {
      min-width: 44px;
      justify-content: center;
    }
  }
`;var W=class extends x{static{this.properties={hass:{attribute:!1},_config:{state:!0},_data:{state:!0},_error:{state:!0}}}setConfig(t){if(!t)throw new Error("Invalid configuration");this._config=t}get days(){return 1}connectedCallback(){super.connectedCallback(),this.hass&&!this._unsubscribe&&this._subscribe(),this._dayCheck=window.setInterval(()=>{this.hass&&this._loadedFor&&b(y(this.hass))!==this._loadedFor&&this.load()},6e4)}disconnectedCallback(){super.disconnectedCallback(),window.clearInterval(this._dayCheck),this._unsubscribe?.then(t=>t()).catch(()=>{}),this._unsubscribe=void 0}willUpdate(t){t.has("hass")&&this.hass&&!this._unsubscribe&&this.isConnected&&this._subscribe()}_subscribe(){this._unsubscribe=le(this.hass,()=>{window.clearTimeout(this._reloadHandle),this._reloadHandle=window.setTimeout(()=>this.load(),150)}),this._unsubscribe.catch(t=>this._error=$(t)),this.load()}async load(){try{let t=b(y(this.hass));this._data=await oe(this.hass,t,this.days),this._loadedFor=t,this._error=void 0}catch(t){this._error=$(t)}}getCardSize(){return 3}static{this.styles=[R,k`
      ha-card {
        padding: 16px;
        display: flex;
        flex-direction: column;
        gap: 10px;
      }
      .header {
        font-size: 1.2em;
        font-weight: 500;
      }
      .day {
        display: grid;
        grid-template-columns: 110px 1fr;
        gap: 4px 8px;
      }
      .day + .day {
        border-top: 1px solid var(--divider-color);
        padding-top: 8px;
      }
      .day-title {
        font-weight: 500;
      }
      .day.today .day-title {
        color: var(--primary-color);
      }
      .meal {
        display: flex;
        gap: 6px;
      }
      .slot {
        color: var(--secondary-text-color);
        min-width: 90px;
      }
      .step {
        font-size: 1.3em;
        line-height: 1.35;
      }
      .progress {
        height: 4px;
        border-radius: 2px;
        background: var(--secondary-background-color);
        overflow: hidden;
      }
      .progress div {
        height: 100%;
        background: var(--primary-color);
      }
      .time {
        font-variant-numeric: tabular-nums;
        font-weight: 500;
      }
    `]}},ue=class extends W{static getStubConfig(){return{days:3}}get days(){return Math.max(1,Math.min(14,this._config?.days??3))}getCardSize(){return 1+this.days}render(){if(!this._config)return c;let t=g(this.hass),e=this._data,s=this._data?T(this._data.start_date):y(this.hass),i=b(y(this.hass));return o`<ha-card>
      <div class="header">${this._config.title??t("week")}</div>
      ${this._error?o`<div class="error">${this._error}</div>`:c}
      ${e?Array.from({length:this.days},(r,a)=>{let d=P(s,a),l=b(d),h=e.meals.filter(p=>p.day===l);return o`<div class="day ${l===i?"today":""}">
              <div class="day-title">${He(this.hass,d,T(i))}</div>
              <div>
                ${h.length?h.map(p=>o`<div class="meal">
                        <span class="slot">${t(p.slot)}</span>
                        <span>${p.title}${p.leftovers_from?` (${t("leftovers")})`:""}</span>
                      </div>`):o`<span class="muted">${t("nothing_planned")}</span>`}
              </div>
            </div>`}):c}
    </ha-card>`}},me=class extends W{static{this.properties={...W.properties,_timers:{state:!0},_now:{state:!0}}}static getStubConfig(){return{}}constructor(){super(),this._timers=[],this._now=Date.now()}connectedCallback(){super.connectedCallback(),this._clock=window.setInterval(()=>{this._timers.some(t=>t.status==="active")&&(this._now=Date.now())},1e3)}disconnectedCallback(){super.disconnectedCallback(),window.clearInterval(this._clock),this._unsubscribeTimers?.then(t=>t()).catch(()=>{}),this._unsubscribeTimers=void 0,this._timerEntity=void 0}async load(){await super.load();let t=this._data?.entities.cooking_timers;t&&t!==this._timerEntity&&(this._timerEntity=t,this._unsubscribeTimers=ce(this.hass,t,e=>{this._timers=e,this._now=Date.now()}))}_do(t,e,s=!0){v(this.hass,t,e,s).catch(i=>this._error=$(i))}render(){if(!this._config)return c;let t=g(this.hass),e=this._data?.cooking,s=this._timers.filter(d=>d.status==="active"||d.status==="paused"),i=o`<div class="header">${this._config.title??t("cooking")}</div>`;if(!e?.active||!e.steps||!e.step){let d=this._data?.meals.find(l=>l.recipe_id&&l.status==="planned"&&!l.leftovers_from);return o`<ha-card>
        ${i}
        ${this._error?o`<div class="error">${this._error}</div>`:c}
        <div class="muted">${t("not_cooking")}</div>
        ${d?o`<div class="row">
              <span class="grow">${t(d.slot)}: ${d.title}</span>
              <button class="primary" @click=${()=>this._do("start_cooking",{date:d.day,slot:d.slot})}>
                <ha-icon icon="mdi:chef-hat"></ha-icon>${t("cook")}
              </button>
            </div>`:c}
      </ha-card>`}let r=e.steps[e.step-1],a=e.total_steps??e.steps.length;return o`<ha-card>
      ${i}
      ${this._error?o`<div class="error">${this._error}</div>`:c}
      <div class="row muted">
        <b class="grow">${e.recipe}</b>
        <span>${t("step_of",{n:e.step,total:a})}</span>
      </div>
      <div class="progress"><div style="width:${100*e.step/(a||1)}%"></div></div>
      <div class="step">${r.text}</div>
      ${s.map(d=>o`<div class="row">
          <ha-icon icon="mdi:timer-outline"></ha-icon>
          <span class="grow">${d.name??""}</span>
          <span class="time">${he(de(d,this._now))}</span>
        </div>`)}
      <div class="row">
        <button
          title=${t("previous")}
          aria-label=${t("previous")}
          ?disabled=${e.step<=1}
          @click=${()=>this._do("cooking_step",{action:"previous"})}
        >
          <ha-icon icon="mdi:chevron-left"></ha-icon>
        </button>
        ${r.duration_s?o`<button
              aria-label=${t("start_timer",{time:U(this.hass,r.duration_s)})}
              @click=${()=>this._do("start_cooking_timer",{})}
            >
              <ha-icon icon="mdi:timer-play-outline"></ha-icon>${U(this.hass,r.duration_s)}
            </button>`:c}
        <span class="grow"></span>
        ${e.step<a?o`<button class="primary" @click=${()=>this._do("cooking_step",{action:"next"})}>
              ${t("next")}<ha-icon icon="mdi:chevron-right"></ha-icon>
            </button>`:o`<button class="primary" @click=${()=>this._do("finish_cooking",{cooked:!0},!1)}>
              <ha-icon icon="mdi:check"></ha-icon>${t("finish")}
            </button>`}
      </div>
    </ha-card>`}},_e=class extends W{static getStubConfig(){return{chat:!0}}getCardSize(){return 6}render(){if(!this._config)return c;let t=g(this.hass);return o`<ha-card>
      <div class="header">${this._config.title??t("ask")}</div>
      ${this._error?o`<div class="error">${this._error}</div>`:c}
      ${this._data?o`<gustl-ask
            embedded
            .chat=${this._config.chat??!0}
            .hass=${this.hass}
            .data=${this._data}
          ></gustl-ask>`:c}
    </ha-card>`}};var Le="ha-voice-command-dialog";function Oe(n){if(!n)return;if(n.auth?.external?.config?.hasAssist)return"app";if((n.config?.components?.includes("conversation")??!0)&&customElements.get(Le))return"dialog"}function ct(n,t,e){let s=Oe(t),i=e??"last_used";return s==="app"?(t.auth.external.fireMessage({type:"assist/show",payload:{pipeline_id:i,start_listening:!0}}),!0):s==="dialog"?(n.dispatchEvent(new CustomEvent("show-dialog",{bubbles:!0,composed:!0,detail:{dialogTag:Le,dialogImport:()=>customElements.whenDefined(Le),dialogParams:{pipeline_id:i,start_listening:!0}}})),!0):!1}var Pt=["prompt_today","prompt_tomorrow","prompt_quick"],ge=class extends x{constructor(){super();this._conversationId=null;this._pipelinesLoaded=!1;this._asked=[];this._suggest=async()=>{this._loading=!0,this._error=void 0,this._note=void 0;let e=this._have.split(",").map(s=>s.trim()).filter(Boolean);try{this._asked=e,this._result=await v(this.hass,"suggest_meals",{...e.length?{ingredients:e}:{},...this._wishes.trim()?{wishes:this._wishes.trim()}:{}})}catch(s){this._error=$(s)}finally{this._loading=!1}};this._ask=e=>{e.preventDefault(),this._send(this._question)};this._voice=()=>{ct(this,this.hass,this._pipeline)};this._reset=()=>{this._chat=[],this._conversationId=null};this.chat=!0,this.embedded=!1,this._chat=[],this._pipelines=[],this._pipelinesReady=!1,this._question="",this._asking=!1,this._have="",this._wishes="",this._loading=!1}static{this.properties={hass:{attribute:!1},data:{attribute:!1},chat:{type:Boolean},embedded:{type:Boolean,reflect:!0},_chat:{state:!0},_pipelines:{state:!0},_pipeline:{state:!0},_pipelinesReady:{state:!0},_question:{state:!0},_asking:{state:!0},_have:{state:!0},_wishes:{state:!0},_result:{state:!0},_loading:{state:!0},_open:{state:!0},_note:{state:!0},_error:{state:!0}}}willUpdate(){this.chat&&this.hass&&!this._pipelinesLoaded&&(this._pipelinesLoaded=!0,this._loadPipelines())}async _loadPipelines(){try{let e=await this.hass.callWS({type:"assist_pipeline/pipeline/list"});this._pipelines=e.pipelines,this._pipeline=e.preferred_pipeline??e.pipelines[0]?.id}catch{}finally{this._pipelinesReady=!0}}get _selected(){return this._pipelines.find(e=>e.id===this._pipeline)}get _builtinAgent(){if(!this._pipelinesReady)return!1;let e=this._selected?.conversation_engine??"conversation.home_assistant";return e==="conversation.home_assistant"||e==="homeassistant"}render(){let e=g(this.hass);return o`
      ${this._error?o`<div class="banner error">${this._error}</div>`:c}
      ${this._note?o`<div class="banner">${this._note}</div>`:c}
      ${this.chat?this._renderChat():c}

      <section class="card">
        <h3>${e("suggestions")}</h3>
        <div class="row wrap">
          <input
            class="grow"
            .value=${this._have}
            placeholder=${e("at_hand")}
            aria-label=${e("at_hand")}
            @input=${s=>this._have=s.target.value}
          />
          <input
            class="grow"
            .value=${this._wishes}
            placeholder=${e("wishes")}
            aria-label=${e("wishes")}
            @input=${s=>this._wishes=s.target.value}
          />
          <button
            class="primary"
            ?disabled=${this._loading}
            aria-busy=${this._loading?"true":"false"}
            @click=${this._suggest}
          >
            <ha-icon icon="mdi:lightbulb-on-outline"></ha-icon>
            ${this._loading?e("thinking"):e("suggest")}
          </button>
        </div>
        ${this._result?this._renderResult(this._result):c}
      </section>
    `}_renderChat(){let e=g(this.hass),s=Oe(this.hass),i=!this._chat.length&&!this._asking;return o`<section class="card chat">
        <div class="messages" role="log" aria-live="polite" aria-label=${e("ask")}>
          ${i&&!this._builtinAgent?o`<div class="empty">
                <ha-icon icon="mdi:chat-processing-outline"></ha-icon>
                <span>${e("chat_empty")}</span>
              </div>`:c}
          ${this._chat.map(r=>o`<div class="message ${r.from} ${r.error?"failed":""}">${r.text}</div>`)}
          ${this._asking?o`<div class="message assistant typing" aria-label=${e("thinking")}>
                <span></span><span></span><span></span>
              </div>`:c}
        </div>
        ${this._builtinAgent?o`<p class="hint">${e("builtin_agent_hint")}</p>`:c}
        ${this._chat.length||this._builtinAgent?c:o`<div class="prompts">
              ${Pt.map(r=>o`<button
                  type="button"
                  class="prompt"
                  ?disabled=${this._asking}
                  @click=${()=>this._send(e(r))}
                >
                  ${e(r)}
                </button>`)}
            </div>`}
        <form class="row nowrap" @submit=${this._ask}>
          <input
            class="grow"
            .value=${this._question}
            placeholder=${e("ask_placeholder")}
            aria-label=${e("ask_placeholder")}
            enterkeyhint="send"
            autocomplete="off"
            @input=${r=>this._question=r.target.value}
          />
          ${s?o`<button
                type="button"
                class="icon"
                title=${e("voice")}
                aria-label=${e("voice")}
                @click=${this._voice}
              >
                <ha-icon icon="mdi:microphone"></ha-icon>
              </button>`:c}
          <button
            class="primary"
            type="submit"
            title=${e("send")}
            aria-label=${e("send")}
            ?disabled=${this._asking||!this._question.trim()}
          >
            <ha-icon icon="mdi:send"></ha-icon><span class="label">${e("send")}</span>
          </button>
        </form>
        ${this._pipelines.length>1||this._chat.length?o`<div class="row">
              ${this._pipelines.length>1?o`<select
                    class="agent"
                    aria-label=${e("assistant")}
                    title=${e("assistant")}
                    .value=${this._pipeline??""}
                    @change=${r=>{this._pipeline=r.target.value,this._reset()}}
                  >
                    ${this._pipelines.map(r=>o`<option value=${r.id} ?selected=${r.id===this._pipeline}>${r.name}</option>`)}
                  </select>`:c}
              <span class="grow"></span>
              ${this._chat.length?o`<button type="button" class="flat" @click=${this._reset}>
                    <ha-icon icon="mdi:refresh"></ha-icon>${e("new_chat")}
                  </button>`:c}
            </div>`:c}
        <details class="muted small">
          <summary>${e("chat_how")}</summary>
          ${s?o`<p>${e("voice_hint")}</p>`:c}
          <p>${e("chat_hint")}</p>
        </details>
      </section>`}_renderResult(e){let s=g(this.hass);return o`
      ${e.available.length?o`<div class="muted small">${s("at_hand_used")}: ${e.available.join(", ")}</div>`:c}
      <h4>${s("from_recipes")}</h4>
      ${e.recipes.length?o`<div class="grid">${e.recipes.map(i=>this._renderRecipe(i))}</div>`:o`<p class="muted">${s("no_suggestions")}</p>`}
      <h4>${s("ideas")}</h4>
      ${e.ideas.length?o`<div class="grid">${e.ideas.map(i=>this._renderIdea(i))}</div>`:o`<p class="muted">${s("no_ai_ideas")}</p>`}
    `}_missing(e){let s=g(this.hass);return e.length?o`<div class="small"><b>${s("missing")}:</b> ${e.join(", ")}</div>`:o`<div class="small ok">✓ ${s("nothing_missing")}</div>`}_renderRecipe(e){let s=g(this.hass),i=this.data.settings.slots[this.data.settings.slots.length-1]??"dinner";return o`<div class="suggestion">
      <div class="name">${e.recipe}</div>
      <div class="small muted">
        ${e.total_minutes?N(this.hass,e.total_minutes)+" \xB7 ":""}${s("uses")}:
        ${e.uses.join(", ")}
      </div>
      ${this._missing(e.missing)}
      <div class="row wrap">
        ${this.embedded?c:o`<button @click=${()=>this._event("gustl-open-recipe",e.recipe_id)}>
              <ha-icon icon="mdi:book-open-variant"></ha-icon>${s("show_recipe")}
            </button>`}
        <button
          @click=${()=>this._do(async()=>(await v(this.hass,"set_meal",{date:b(y(this.hass)),slot:i,recipe_id:e.recipe_id}),s("planned",{n:1})))}
        >
          <ha-icon icon="mdi:calendar-plus"></ha-icon>${s("plan_today")}
        </button>
        ${e.missing.length?o`<button
              @click=${()=>this._do(async()=>{let r=await v(this.hass,"add_to_shopping_list",{recipe_id:e.recipe_id,...this._asked.length?{ingredients:this._asked}:{}});return s("added",{n:r.added.length})})}
            >
              <ha-icon icon="mdi:cart-plus"></ha-icon>${s("add_missing")}
            </button>`:c}
      </div>
    </div>`}_renderIdea(e){let s=g(this.hass),i=this._open===e.name;return o`<div class="suggestion idea">
      <div class="name">${e.name}</div>
      ${e.description?o`<div class="small">${e.description}</div>`:c}
      <div class="small muted">
        ${e.total_minutes?N(this.hass,e.total_minutes):""}
        ${e.uses.length?o` · ${s("uses")}: ${e.uses.join(", ")}`:c}
      </div>
      ${this._missing(e.missing)}
      <button class="flat small" @click=${()=>this._open=i?void 0:e.name}>
        <ha-icon icon=${i?"mdi:chevron-up":"mdi:chevron-down"}></ha-icon>
        ${s("ingredients")} & ${s("steps")}
      </button>
      ${i?o`<ul class="small">${e.ingredients.map(r=>o`<li>${r}</li>`)}</ul>
            <ol class="small">${e.steps.map(r=>o`<li>${r}</li>`)}</ol>`:c}
      <div class="row wrap">
        <button
          @click=${()=>this._do(async()=>{let r=await v(this.hass,"create_recipe",{name:e.name,servings:e.servings,ingredients:e.ingredients,steps:e.steps,tags:e.tags,...e.description?{description:e.description}:{},...e.total_minutes?{total_minutes:e.total_minutes}:{}});return this.embedded||this._event("gustl-open-recipe",r.recipe.id),s("saved")})}
        >
          <ha-icon icon="mdi:content-save-outline"></ha-icon>${s("save_recipe")}
        </button>
        ${e.missing.length?o`<button
              @click=${()=>this._do(async()=>{let r=await v(this.hass,"add_to_shopping_list",{items:e.missing});return s("added",{n:r.added.length})})}
            >
              <ha-icon icon="mdi:cart-plus"></ha-icon>${s("add_missing")}
            </button>`:c}
      </div>
    </div>`}_event(e,s){this.dispatchEvent(new CustomEvent(e,{detail:s,bubbles:!0,composed:!0}))}async _do(e){this._error=void 0,this._note=void 0;try{this._note=await e()}catch(s){this._error=$(s)}}async _send(e){let s=e.trim();if(!(!s||this._asking)){this._chat=[...this._chat,{from:"user",text:s}],this._question="",this._asking=!0,this._error=void 0;try{let i=await this.hass.callWS({type:"conversation/process",text:s,conversation_id:this._conversationId,...this._selected?{agent_id:this._selected.conversation_engine,language:this._selected.conversation_language}:{language:this.hass.language}});this._conversationId=i.conversation_id;let r=i.response?.speech?.plain?.speech??"";this._chat=[...this._chat,{from:"assistant",text:r||"\u2026"}]}catch(i){this._chat=[...this._chat,{from:"assistant",text:$(i),error:!0}],this._question||(this._question=s)}finally{this._asking=!1}}}updated(e){if(e.has("_chat")||e.has("_asking")){let s=this.renderRoot.querySelector(".messages");s&&(s.scrollTop=s.scrollHeight)}}static{this.styles=[R,k`
      :host {
        display: flex;
        flex-direction: column;
        gap: 12px;
      }
      .banner {
        padding: 10px 14px;
        border-radius: 8px;
        background: var(--secondary-background-color);
      }
      .nowrap {
        flex-wrap: nowrap;
      }
      select.agent {
        max-width: 60%;
        padding: 8px;
        border-radius: 8px;
        border: 1px solid var(--divider-color);
        background: var(--card-background-color);
        color: var(--primary-text-color);
      }
      .nowrap input {
        min-width: 0;
      }
      :host([embedded]) .card {
        border: none;
        padding: 0;
        background: none;
      }
      .chat {
        display: flex;
        flex-direction: column;
        gap: 10px;
      }
      .messages {
        display: flex;
        flex-direction: column;
        gap: 8px;
        max-height: 50vh;
        overflow-y: auto;
      }
      .message {
        padding: 8px 12px;
        border-radius: 12px;
        max-width: 80%;
        white-space: pre-wrap;
      }
      .message.user {
        align-self: flex-end;
        background: var(--primary-color);
        color: var(--text-primary-color, #fff);
      }
      .message.assistant {
        align-self: flex-start;
        background: var(--secondary-background-color);
      }
      .message.failed {
        color: var(--error-color);
      }
      .empty {
        display: flex;
        align-items: center;
        gap: 10px;
        color: var(--secondary-text-color);
        padding: 4px 2px;
      }
      .empty ha-icon {
        --mdc-icon-size: 28px;
        flex: none;
      }
      .typing {
        display: flex;
        gap: 4px;
        padding: 12px 14px;
      }
      .typing span {
        width: 7px;
        height: 7px;
        border-radius: 50%;
        background: var(--secondary-text-color);
        animation: blink 1.2s infinite ease-in-out;
      }
      .typing span:nth-child(2) {
        animation-delay: 0.2s;
      }
      .typing span:nth-child(3) {
        animation-delay: 0.4s;
      }
      @keyframes blink {
        0%,
        80%,
        100% {
          opacity: 0.25;
        }
        40% {
          opacity: 1;
        }
      }
      @media (prefers-reduced-motion: reduce) {
        .typing span {
          animation: none;
          opacity: 0.6;
        }
      }
      .hint {
        margin: 0;
        padding: 10px 14px;
        border-radius: 8px;
        border: 1px solid var(--warning-color, #ffa600);
      }
      .prompts {
        display: flex;
        gap: 8px;
        overflow-x: auto;
        scrollbar-width: none;
        padding-bottom: 2px;
      }
      .prompt {
        white-space: nowrap;
        flex: none;
        border-color: var(--primary-color);
        color: var(--primary-color);
      }
      details summary {
        cursor: pointer;
        padding: 4px 0;
      }
      details p {
        margin: 6px 0;
      }
      @media (max-width: 600px) {
        .label {
          display: none;
        }
        .prompts {
          flex-wrap: wrap;
        }
        .prompt {
          white-space: normal;
          flex: 1 1 auto;
          text-align: left;
        }
      }
      .wrap {
        flex-wrap: wrap;
      }
      .small {
        font-size: 0.9em;
      }
      .ok {
        color: var(--success-color, green);
      }
      .grid {
        display: grid;
        grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
        gap: 10px;
      }
      .suggestion {
        border: 1px solid var(--divider-color);
        border-radius: 10px;
        padding: 10px 12px;
        display: flex;
        flex-direction: column;
        gap: 6px;
      }
      .idea {
        border-style: dashed;
      }
      .name {
        font-weight: 500;
      }
      h4 {
        margin: 14px 0 6px;
      }
      ul,
      ol {
        margin: 0;
        padding-left: 20px;
      }
    `]}};var Rt={week:"mdi:calendar-week",recipes:"mdi:book-open-variant",ask:"mdi:chat-question-outline",shopping:"mdi:cart-outline"},Ie=n=>({name:"",servings:n,ingredients:"",steps:"",total_minutes:"",tags:""}),fe=class extends x{constructor(){super();this._onKey=e=>{e.key==="Escape"&&this._picker&&this._closePicker()};this._onOpenRecipe=e=>{this._tab="recipes",this._run(()=>this._openRecipe(e.detail))};this._planWeek=()=>{let e=g(this.hass);this._run(async()=>{let s=await v(this.hass,"generate_plan",{start_date:b(this._start),days:7,overwrite:this._replan,...this._wishes.trim()?{wishes:this._wishes.trim()}:{}});this._showPlan=!1,this._message=e("planned",{n:s.meals.length})+(s.unfilled.length?" "+e("unfilled",{n:s.unfilled.length}):"")})};this._generateShopping=()=>{let e=g(this.hass);this._run(async()=>{let s=await v(this.hass,"generate_shopping_list",{start_date:b(this._start),end_date:b(P(this._start,6))});this._message=e("shopping_done",{n:s.items.length})})};this._import=()=>{let e=this._importText.trim(),s=/^https?:\/\/\S+$/i.test(e);this._run(async()=>{let i=await v(this.hass,"import_recipe",s?{url:e}:{text:e});this._importText="",await this._openRecipe(i.recipe.id)})};this._tab="week",this._start=y(),this._today="",this._query="",this._importText="",this._wishes="",this._replan=!1,this._showPlan=!1,this._busy=!1,this._timers=[],this._now=Date.now()}static{this.properties={hass:{attribute:!1},narrow:{type:Boolean},_tab:{state:!0},_start:{state:!0},_data:{state:!0},_recipe:{state:!0},_servings:{state:!0},_query:{state:!0},_picker:{state:!0},_draft:{state:!0},_importText:{state:!0},_wishes:{state:!0},_replan:{state:!0},_showPlan:{state:!0},_busy:{state:!0},_message:{state:!0},_error:{state:!0},_timers:{state:!0},_now:{state:!0},_today:{state:!0}}}connectedCallback(){super.connectedCallback(),window.addEventListener("keydown",this._onKey),this._clock=window.setInterval(()=>{this._timers.some(e=>e.status==="active")&&(this._now=Date.now()),this.hass&&this._unsubscribe&&this._syncToday()&&this._load()},1e3),this.hass&&this._subscribe()}disconnectedCallback(){super.disconnectedCallback(),window.removeEventListener("keydown",this._onKey),window.clearInterval(this._clock),this._unsubscribe?.then(e=>e()).catch(()=>{}),this._unsubscribeTimers?.then(e=>e()).catch(()=>{}),this._unsubscribe=void 0,this._unsubscribeTimers=void 0,this._timerEntity=void 0}willUpdate(e){e.has("hass")&&this.hass&&!this._unsubscribe&&this._subscribe()}_subscribe(){this._unsubscribe=le(this.hass,()=>this._scheduleReload()),this._unsubscribe.catch(e=>this._error=$(e)),this._syncToday(),this._load()}_syncToday(){let e=b(y(this.hass));if(e===this._today)return!1;let s=!this._today||b(this._start)===this._today;return this._today=e,s&&(this._start=T(e)),!0}_scheduleReload(){window.clearTimeout(this._reloadHandle),this._reloadHandle=window.setTimeout(()=>this._load(),150)}async _load(){try{this._data=await oe(this.hass,b(this._start),7),this._error=void 0;let e=this._data.entities.cooking_timers;e&&e!==this._timerEntity&&(this._timerEntity=e,this._unsubscribeTimers=ce(this.hass,e,s=>{this._timers=s,this._now=Date.now()})),this._recipe&&await this._openRecipe(this._recipe.id,this._servings)}catch(e){this._error=$(e)}}async _run(e,s){this._busy=!0,this._error=void 0,this._message=void 0;try{await e(),s&&(this._message=s)}catch(i){this._error=$(i)}finally{this._busy=!1}}_go(e,s=!1){this._tab=e,this._message=void 0,this._error=void 0,e==="recipes"&&(this._recipe=void 0,this._servings=void 0,s&&this._data&&(this._draft=Ie(this._data.settings.household_size))),window.scrollTo({top:0})}render(){let e=g(this.hass),s=this._data?.cooking.active;return o`
      <div class="toolbar">
        <ha-menu-button .hass=${this.hass} .narrow=${this.narrow}></ha-menu-button>
        <div class="title">Gustl</div>
        <nav aria-label=${e("sections")}>
          ${["week","recipes","ask","shopping","cooking"].map(i=>o`<button
              class="tab ${this._tab===i?"active":""}"
              aria-current=${this._tab===i?"page":"false"}
              @click=${()=>this._go(i)}
            >
              <ha-icon
                icon=${i==="cooking"?s?"mdi:pot-steam":"mdi:chef-hat":Rt[i]}
              ></ha-icon>
              <span>${e(i)}</span>
            </button>`)}
        </nav>
      </div>
      <main>
        ${this._error?o`<div class="banner error" role="alert">${this._error}</div>`:c}
        ${this._message?o`<div class="banner" role="status">${this._message}</div>`:c}
        ${this._data?this._tab==="week"?this._renderWeek(this._data):this._tab==="recipes"?this._renderRecipes(this._data):this._tab==="ask"?o`<gustl-ask
                    .hass=${this.hass}
                    .data=${this._data}
                    @gustl-open-recipe=${this._onOpenRecipe}
                  ></gustl-ask>`:this._tab==="shopping"?o`<gustl-shopping .hass=${this.hass} .data=${this._data}></gustl-shopping>`:this._renderCooking(this._data):o`<p class="muted">…</p>`}
      </main>
      ${this._picker&&this._data?this._renderPicker(this._data,this._picker):c}
    `}_renderWeek(e){let s=g(this.hass),i=Array.from({length:7},(h,p)=>P(this._start,p)),r=this._today||b(y(this.hass)),a=new Map(e.meals.map(h=>[`${h.day}|${h.slot}`,h])),d=i.some(h=>b(h)===r),l=i.some(h=>e.meals.some(p=>p.day===b(h)));return o`
      <div class="row actions">
        <button
          class="flat"
          title=${s("previous_week")}
          aria-label=${s("previous_week")}
          @click=${()=>this._shift(-7)}
        >
          <ha-icon icon="mdi:chevron-left"></ha-icon>
        </button>
        <button ?disabled=${d} @click=${()=>this._shift(0)}>${s("today")}</button>
        <button
          class="flat"
          title=${s("next_week")}
          aria-label=${s("next_week")}
          @click=${()=>this._shift(7)}
        >
          <ha-icon icon="mdi:chevron-right"></ha-icon>
        </button>
        <span class="grow"></span>
        <button
          ?disabled=${this._busy}
          aria-expanded=${this._showPlan?"true":"false"}
          @click=${()=>this._showPlan=!this._showPlan}
        >
          <ha-icon icon="mdi:calendar-star"></ha-icon>${s("plan_week")}
        </button>
        <button ?disabled=${this._busy} @click=${this._generateShopping}>
          <ha-icon icon="mdi:cart-plus"></ha-icon>${s("shopping_list")}
        </button>
      </div>
      ${this._showPlan?o`<div class="card row plan">
            <input
              class="grow"
              .value=${this._wishes}
              placeholder=${s("wishes")}
              @input=${h=>this._wishes=h.target.value}
            />
            <label class="row">
              <input
                type="checkbox"
                .checked=${this._replan}
                @change=${h=>this._replan=h.target.checked}
              />${s("replan")}
            </label>
            <button class="primary" ?disabled=${this._busy} @click=${this._planWeek}>
              ${this._busy?s("planning"):s("plan")}
            </button>
          </div>`:c}
      ${!l&&!this._showPlan?this._renderWeekEmpty(e):c}
      ${e.expiring.length?o`<div class="card expiring">
            <ha-icon icon="mdi:calendar-alert"></ha-icon>
            <b>${s("expiring")}:</b>
            ${e.expiring.map(h=>h.due?`${h.summary} (${lt(this.hass,T(h.due),T(r))})`:h.summary).join(", ")}
          </div>`:c}
      <div class="week">
        ${i.map(h=>{let p=b(h),u=p===r;return o`<section
            class="day card ${u?"today":""}"
            aria-current=${u?"date":"false"}
            aria-label=${I(this.hass,h,"long")}
          >
            <div class="day-title">
              ${u?o`<span class="today-badge">${s("today")}</span>`:c}
              <span>${I(this.hass,h,"long")}</span>
            </div>
            ${this._slotsFor(e,p).map(_=>this._renderSlot(p,_,a.get(`${p}|${_}`),e.settings.slot_times?.[_]))}
          </section>`})}
      </div>
    `}_renderWeekEmpty(e){let s=g(this.hass),i=e.recipes.length===0;return o`<div class="card onboarding">
      <ha-icon icon=${i?"mdi:book-plus-outline":"mdi:calendar-blank-outline"}></ha-icon>
      <div class="grow">
        <b>${s("week_empty")}</b>
        <div class="muted">${s(i?"recipes_first":"week_empty_hint")}</div>
        <div class="row">
          ${i?o`<button class="primary" @click=${()=>this._go("recipes",!0)}>
                  <ha-icon icon="mdi:plus"></ha-icon>${s("add_recipe")}
                </button>
                <button @click=${()=>this._go("ask")}>
                  <ha-icon icon="mdi:lightbulb-on-outline"></ha-icon>${s("get_ideas")}
                </button>`:o`<button class="primary" ?disabled=${this._busy} @click=${()=>this._showPlan=!0}>
                <ha-icon icon="mdi:calendar-star"></ha-icon>${s("plan_week")}
              </button>`}
        </div>
      </div>
    </div>`}_slotsFor(e,s){let i=new Set(e.settings.slots);for(let r of e.meals)r.day===s&&i.add(r.slot);return["breakfast","lunch","dinner"].filter(r=>i.has(r))}_renderSlot(e,s,i,r){let a=g(this.hass),d=r?`${a(s)} \xB7 ${ot(this.hass,r)}`:a(s);return i?o`<div class="slot ${i.status}">
      <div class="muted small">${d}</div>
      <div class="meal-title">
        ${i.recipe_id?o`<a href="#" @click=${l=>{l.preventDefault(),this._tab="recipes",this._openRecipe(i.recipe_id)}}>${i.title}</a>`:i.title}
      </div>
      <div class="row small">
        ${i.leftovers_from?o`<span class="chip">${a("leftovers")}</span>`:c}
        ${i.cook_double?o`<span class="chip">${a("cook_double")}</span>`:c}
        ${i.status==="cooked"?o`<span class="chip">${a("cooked")}</span>`:c}
        <span class="grow"></span>
        ${i.recipe_id&&i.status==="planned"&&!i.leftovers_from?o`<button
              class="flat"
              title=${a("cook")}
              aria-label="${a("cook")}: ${i.title}"
              @click=${()=>this._startCooking({date:e,slot:s})}
            >
              <ha-icon icon="mdi:chef-hat"></ha-icon>
            </button>`:c}
        <button
          class="flat"
          title=${a("remove")}
          aria-label="${a("remove")}: ${i.title}"
          @click=${()=>this._run(()=>v(this.hass,"clear_meal",{date:e,slot:s},!1))}
        >
          <ha-icon icon="mdi:close"></ha-icon>
        </button>
      </div>
    </div>`:o`<button
        class="slot empty"
        aria-label="${a("add_meal")}: ${I(this.hass,T(e),"long")}, ${a(s)}"
        @click=${l=>this._openPicker(e,s,l.currentTarget)}
      >
        <span class="muted">${d}</span>
        <ha-icon icon="mdi:plus"></ha-icon>
      </button>`}_openPicker(e,s,i){this._pickerOrigin=i,this._picker={day:e,slot:s,filter:""};let r=window.matchMedia?.("(pointer: coarse)").matches;this.updateComplete.then(()=>this.renderRoot.querySelector(r?".dialog":".dialog input")?.focus())}_closePicker(){this._picker=void 0,this._pickerOrigin?.focus(),this._pickerOrigin=void 0}_renderPicker(e,s){let i=g(this.hass),r=s.filter.trim(),a=r.toLocaleLowerCase(),d=e.recipes.filter(m=>m.name.toLocaleLowerCase().includes(a)||m.tags.some(f=>f.toLocaleLowerCase().includes(a))),l=d.find(m=>m.name.toLocaleLowerCase()===a),h=()=>this._closePicker(),p=m=>this._run(async()=>{await v(this.hass,"set_meal",{date:s.day,slot:s.slot,...m}),h()}),u=m=>{if(m.preventDefault(),!r)return;let f=l??(d.length===1?d[0]:void 0);p(f?{recipe_id:f.id}:{title:r})},_=`${I(this.hass,T(s.day),"long")} \xB7 ${i(s.slot)}`;return o`<div class="backdrop" @click=${h}>
      <div
        class="dialog card"
        role="dialog"
        aria-modal="true"
        aria-label=${_}
        tabindex="-1"
        @click=${m=>m.stopPropagation()}
      >
        <div class="row nowrap">
          <h3 class="grow">${_}</h3>
          <button class="flat" title=${i("close")} aria-label=${i("close")} @click=${h}>
            <ha-icon icon="mdi:close"></ha-icon>
          </button>
        </div>
        <form class="row nowrap" @submit=${u}>
          <input
            class="grow"
            type="search"
            enterkeyhint="done"
            autocomplete="off"
            placeholder=${i("picker_search")}
            aria-label=${i("picker_search")}
            .value=${s.filter}
            @input=${m=>this._picker={...s,filter:m.target.value}}
          />
        </form>
        ${r&&!l?o`<button class="primary use-text" ?disabled=${this._busy} @click=${()=>p({title:r})}>
              <ha-icon icon="mdi:pencil-plus-outline"></ha-icon>
              <span class="grow">${i("use_text",{text:r})}</span>
            </button>`:c}
        <div class="picker-list">
          ${d.map(m=>o`<button class="flat item" ?disabled=${this._busy} @click=${()=>p({recipe_id:m.id})}>
              <span class="grow">${m.name}</span>
              ${m.total_minutes?o`<span class="muted">${N(this.hass,m.total_minutes)}</span>`:c}
            </button>`)}
          ${!d.length&&e.recipes.length?o`<p class="muted">${i("no_match")}</p>`:c}
        </div>
      </div>
    </div>`}_shift(e){e===0?this._start=y(this.hass):this._start=P(this._start,e),this._load()}_renderRecipes(e){if(this._recipe)return this._renderRecipe(this._recipe);if(this._draft)return this._renderDraft(this._draft);let s=g(this.hass),i=this._query.toLocaleLowerCase(),r=e.recipes.filter(a=>a.name.toLocaleLowerCase().includes(i)||a.tags.some(d=>d.toLocaleLowerCase().includes(i)));return o`
      <div class="card import">
        <div class="row">
          <textarea
            class="grow import-text"
            rows="1"
            placeholder=${s("import_hint")}
            aria-label=${s("import_hint")}
            .value=${this._importText}
            @input=${a=>this._importText=a.target.value}
          ></textarea>
          <button
            class="primary"
            ?disabled=${this._busy||!this._importText.trim()}
            @click=${this._import}
          >
            <ha-icon icon="mdi:web-plus"></ha-icon>
            ${this._busy?s("importing"):s("import")}
          </button>
          <button @click=${()=>this._draft=Ie(e.settings.household_size)}>
            <ha-icon icon="mdi:plus"></ha-icon>${s("new_recipe")}
          </button>
        </div>
      </div>
      ${e.recipes.length===0?o`<div class="card onboarding">
            <ha-icon icon="mdi:book-open-page-variant-outline"></ha-icon>
            <div class="grow">
              <div class="muted">${s("no_recipes")}</div>
              <div class="row">
                <button
                  @click=${()=>this.renderRoot.querySelector(".import-text")?.focus()}
                >
                  <ha-icon icon="mdi:link-variant-plus"></ha-icon>${s("import")}
                </button>
                <button @click=${()=>this._draft=Ie(e.settings.household_size)}>
                  <ha-icon icon="mdi:plus"></ha-icon>${s("new_recipe")}
                </button>
                <button @click=${()=>this._go("ask")}>
                  <ha-icon icon="mdi:lightbulb-on-outline"></ha-icon>${s("get_ideas")}
                </button>
              </div>
            </div>
          </div>`:o`<input
            class="full search"
            type="search"
            placeholder=${s("search")}
            aria-label=${s("search")}
            .value=${this._query}
            @input=${a=>this._query=a.target.value}
          />`}
      <div class="recipes">
        ${r.map(a=>o`<button class="recipe card" @click=${()=>this._openRecipe(a.id)}>
            ${a.image_url?o`<img src=${a.image_url} alt="" loading="lazy" referrerpolicy="no-referrer" />`:o`<div class="placeholder"><ha-icon icon="mdi:silverware-fork-knife"></ha-icon></div>`}
            <div class="recipe-name">${a.name}</div>
            <div class="row small muted">
              ${a.total_minutes?N(this.hass,a.total_minutes):c}
              ${a.tags.slice(0,3).map(d=>o`<span class="chip">${d}</span>`)}
            </div>
          </button>`)}
      </div>
    `}_renderRecipe(e){let s=g(this.hass),i=this._servings??e.servings_shown;return o`<div class="card detail">
      <div class="row">
        <button class="flat" @click=${()=>{this._recipe=void 0,this._servings=void 0}}>
          <ha-icon icon="mdi:arrow-left"></ha-icon>${s("back")}
        </button>
        <span class="grow"></span>
        <button class="primary" @click=${()=>this._startCooking({recipe_id:e.id,servings:i})}>
          <ha-icon icon="mdi:chef-hat"></ha-icon>${s("start_cooking")}
        </button>
        <button @click=${()=>this._delete(e)}>
          <ha-icon icon="mdi:delete-outline"></ha-icon>${s("delete")}
        </button>
      </div>
      <h2>${e.name}</h2>
      ${e.description?o`<p>${e.description}</p>`:c}
      <div class="row muted">
        ${e.total_minutes?o`<span>${N(this.hass,e.total_minutes)}</span>`:c}
        ${e.tags.map(r=>o`<span class="chip">${r}</span>`)}
        ${e.source.url?o`<a href=${e.source.url} target="_blank" rel="noreferrer">${s("source")}: ${e.source.name??e.source.url}</a>`:c}
      </div>
      <div class="columns">
        <section>
          <h3>${s("ingredients")}</h3>
          <div class="row">
            <button
              class="flat"
              title=${s("fewer_servings")}
              aria-label=${s("fewer_servings")}
              ?disabled=${i<=1}
              @click=${()=>this._scale(e,i-1)}
            >
              <ha-icon icon="mdi:minus"></ha-icon>
            </button>
            <b aria-live="polite">${i} ${s("servings")}</b>
            <button
              class="flat"
              title=${s("more_servings")}
              aria-label=${s("more_servings")}
              @click=${()=>this._scale(e,i+1)}
            >
              <ha-icon icon="mdi:plus"></ha-icon>
            </button>
          </div>
          <ul>${e.ingredients_text.map(r=>o`<li>${r}</li>`)}</ul>
        </section>
        <section>
          <h3>${s("steps")}</h3>
          <ol>
            ${e.steps.map(r=>o`<li>
                ${r.text}
                ${r.duration_s?o`<span class="chip">⏱ ${U(this.hass,r.duration_s)}</span>`:c}
                ${r.temperature_c?o`<span class="chip">🌡 ${r.temperature_c} °C</span>`:c}
              </li>`)}
          </ol>
        </section>
      </div>
      ${e.notes?o`<p class="muted">${e.notes}</p>`:c}
    </div>`}_renderDraft(e){let s=g(this.hass),i=r=>a=>{this._draft={...e,[r]:a.target.value}};return o`<div class="card form">
      <h2>${s("new_recipe")}</h2>
      <label>${s("name")}<input .value=${e.name} @input=${i("name")} /></label>
      <div class="row">
        <label>${s("servings")}<input type="number" min="1" .value=${String(e.servings)} @input=${i("servings")} /></label>
        <label>${s("total_minutes")}<input type="number" min="0" .value=${e.total_minutes} @input=${i("total_minutes")} /></label>
      </div>
      <label>${s("ingredients")}<textarea placeholder=${s("ingredients_hint")} .value=${e.ingredients} @input=${i("ingredients")}></textarea></label>
      <label>${s("steps")}<textarea placeholder=${s("steps_hint")} .value=${e.steps} @input=${i("steps")}></textarea></label>
      <label>${s("tags")}<input .value=${e.tags} @input=${i("tags")} /></label>
      <div class="row end">
        <button @click=${()=>this._draft=void 0}>${s("cancel")}</button>
        <button class="primary" ?disabled=${this._busy||!e.name.trim()} @click=${()=>this._saveDraft(e)}>
          ${s("save")}
        </button>
      </div>
    </div>`}async _openRecipe(e,s){try{this._recipe=await at(this.hass,e,s),this._servings=this._recipe.servings_shown}catch(i){this._recipe=void 0,this._error=$(i)}}_scale(e,s){s<1||this._openRecipe(e.id,s)}_saveDraft(e){let s=i=>i.split(`
`).map(r=>r.trim()).filter(Boolean);this._run(async()=>{let i=await v(this.hass,"create_recipe",{name:e.name.trim(),servings:Number(e.servings)||1,ingredients:s(e.ingredients),steps:s(e.steps),tags:e.tags.split(",").map(r=>r.trim()).filter(Boolean),...e.total_minutes?{total_minutes:Number(e.total_minutes)}:{}});this._draft=void 0,await this._openRecipe(i.recipe.id)})}_delete(e){let s=g(this.hass);window.confirm(s("delete_confirm",{name:e.name}))&&this._run(async()=>{await v(this.hass,"delete_recipe",{recipe_id:e.id},!1),this._recipe=void 0})}_startCooking(e){this._run(async()=>{await v(this.hass,"start_cooking",e),this._tab="cooking"})}_renderCooking(e){let s=g(this.hass),i=e.cooking,r=this._renderTimers();if(!i.active||!i.steps||!i.step){let l=this._today||b(y(this.hass)),h=e.meals.filter(p=>p.day===l&&p.recipe_id);return o`<div class="card">
          <p><b>${s("not_cooking")}</b></p>
          <p class="muted">${s("cook_hint")}</p>
          ${h.length?o`<h3>${s("todays_meals")}</h3>
                ${h.map(p=>o`<div class="row">
                    <span class="grow">${s(p.slot)}: ${p.title}</span>
                    <button class="primary" @click=${()=>this._startCooking({date:p.day,slot:p.slot})}>
                      <ha-icon icon="mdi:chef-hat"></ha-icon>${s("cook")}
                    </button>
                  </div>`)}`:c}
          <div class="row">
            <button class=${h.length?"":"primary"} @click=${()=>this._go("recipes")}>
              <ha-icon icon="mdi:book-open-variant"></ha-icon>${s("choose_recipe_to_cook")}
            </button>
          </div>
        </div>
        ${r}`}let a=i.steps[i.step-1],d=l=>this._run(()=>v(this.hass,"cooking_step",l));return o`<div class="cooking">
      <div class="card step-card">
        <div class="row muted">
          <b class="grow">${i.recipe}</b>
          <span>${s("step_of",{n:i.step,total:i.total_steps??0})}</span>
        </div>
        <div class="progress"><div style="width:${100*i.step/(i.total_steps||1)}%"></div></div>
        ${a.group?o`<div class="muted">${a.group}</div>`:c}
        <p class="step-text">${a.text}</p>
        <div class="row">
          ${a.temperature_c?o`<span class="chip big">🌡 ${a.temperature_c} °C</span>`:c}
          ${a.duration_s?o`<button ?disabled=${this._busy} @click=${()=>this._run(()=>v(this.hass,"start_cooking_timer",{}))}>
                <ha-icon icon="mdi:timer-play-outline"></ha-icon>
                ${s("start_timer",{time:U(this.hass,a.duration_s)})}
              </button>`:c}
        </div>
        <div class="row nav">
          <button class="big" ?disabled=${i.step<=1} @click=${()=>d({action:"previous"})}>
            <ha-icon icon="mdi:chevron-left"></ha-icon>${s("previous")}
          </button>
          <span class="grow"></span>
          ${i.step<(i.total_steps??0)?o`<button class="primary big" @click=${()=>d({action:"next"})}>
                ${s("next")}<ha-icon icon="mdi:chevron-right"></ha-icon>
              </button>`:o`<button class="primary big" @click=${()=>this._run(()=>v(this.hass,"finish_cooking",{cooked:!0},!1))}>
                <ha-icon icon="mdi:check"></ha-icon>${s("finish")}
              </button>`}
        </div>
      </div>
      <div class="side">
        ${r}
        <div class="card">
          <h3>${s("ingredients")} (${i.servings} ${s("servings")})</h3>
          <ul>${(i.ingredients??[]).map(l=>o`<li>${l}</li>`)}</ul>
        </div>
        <div class="card">
          <ol class="steps">
            ${i.steps.map((l,h)=>o`<li
                class=${h+1===i.step?"current":""}
                aria-current=${h+1===i.step?"step":"false"}
                tabindex="0"
                @click=${()=>d({step:h+1})}
                @keydown=${p=>{(p.key==="Enter"||p.key===" ")&&(p.preventDefault(),d({step:h+1}))}}
              >
                ${l.text}
              </li>`)}
          </ol>
          <button class="flat" @click=${()=>this._run(()=>v(this.hass,"finish_cooking",{cooked:!1},!1))}>
            <ha-icon icon="mdi:close"></ha-icon>${s("stop")}
          </button>
        </div>
      </div>
    </div>`}_renderTimers(){let e=g(this.hass),s=this._timers.filter(a=>a.status==="active"||a.status==="paused");if(!s.length||!this._timerEntity)return c;let i=this._timerEntity,r=(a,d)=>this._run(()=>this.hass.callService("timer_list",a,{timer_id:d.timer_id},{entity_id:i}));return o`<div class="card timers">
      <h3>${e("timers")}</h3>
      ${s.map(a=>{let d=de(a,this._now);return o`<div class="row timer ${d<=0?"done":""}">
          <span class="grow">${a.name??""}</span>
          <b class="time">${he(d)}</b>
          <button
            class="flat"
            title=${a.status==="paused"?e("resume"):e("pause")}
            aria-label=${a.status==="paused"?e("resume"):e("pause")}
            @click=${()=>r(a.status==="paused"?"unpause_timer":"pause_timer",a)}
          >
            <ha-icon icon=${a.status==="paused"?"mdi:play":"mdi:pause"}></ha-icon>
          </button>
          <button
            class="flat"
            title=${e("cancel_timer")}
            aria-label=${e("cancel_timer")}
            @click=${()=>r("cancel_timer",a)}
          >
            <ha-icon icon="mdi:close"></ha-icon>
          </button>
        </div>`})}
    </div>`}static{this.styles=[R,k`
      :host {
        display: block;
        min-height: 100vh;
        background: var(--primary-background-color);
      }
      .toolbar {
        display: flex;
        align-items: center;
        gap: 8px;
        height: var(--header-height, 56px);
        padding: 0 12px;
        background: var(--app-header-background-color, var(--primary-color));
        color: var(--app-header-text-color, #fff);
        position: sticky;
        top: 0;
        z-index: 2;
      }
      .title {
        font-size: 20px;
        margin-right: 16px;
      }
      nav {
        display: flex;
        gap: 4px;
        overflow-x: auto;
      }
      .tab {
        background: none;
        border: none;
        color: inherit;
        opacity: 0.75;
        border-radius: 0;
        border-bottom: 2px solid transparent;
        padding: 14px 10px 12px;
      }
      .tab.active {
        opacity: 1;
        border-bottom-color: currentColor;
      }
      main {
        padding: 16px;
        max-width: 1400px;
        margin: 0 auto;
        display: flex;
        flex-direction: column;
        gap: 12px;
      }
      .banner {
        padding: 10px 14px;
        border-radius: 8px;
        background: var(--secondary-background-color);
      }
      .full {
        width: 100%;
      }
      .small {
        font-size: 0.85em;
      }
      .end {
        justify-content: flex-end;
      }
      .week {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(140px, 1fr));
        gap: 10px;
      }
      .day {
        display: flex;
        flex-direction: column;
        gap: 8px;
        padding: 12px;
      }
      .day.today {
        border-color: var(--primary-color);
        border-width: 2px;
        box-shadow: 0 0 0 1px var(--primary-color) inset;
      }
      .day-title {
        font-weight: 500;
        display: flex;
        align-items: center;
        gap: 6px;
        flex-wrap: wrap;
      }
      .today-badge {
        background: var(--primary-color);
        color: var(--text-primary-color, #fff);
        border-radius: 10px;
        padding: 1px 8px;
        font-size: 0.8em;
      }
      .day.today .slot.empty {
        border-color: var(--primary-color);
      }
      .nowrap {
        flex-wrap: nowrap;
      }
      .nowrap input {
        min-width: 0;
      }
      .dialog h3 {
        margin: 0;
      }
      .dialog:focus {
        outline: none;
      }
      .use-text {
        width: 100%;
        text-align: left;
      }
      .onboarding {
        display: flex;
        gap: 12px;
        align-items: flex-start;
      }
      .onboarding > ha-icon {
        --mdc-icon-size: 32px;
        color: var(--primary-color);
        flex: none;
      }
      .onboarding .row {
        margin-top: 10px;
      }
      .slot {
        border-radius: 8px;
        padding: 8px;
        background: var(--secondary-background-color);
        text-align: left;
        width: 100%;
        box-sizing: border-box;
      }
      .slot.empty {
        border: 1px dashed var(--divider-color);
        background: none;
        justify-content: space-between;
      }
      .slot.cooked {
        opacity: 0.7;
      }
      .meal-title a {
        color: inherit;
        text-decoration: none;
        font-weight: 500;
      }
      .expiring {
        display: flex;
        gap: 6px;
        align-items: center;
        flex-wrap: wrap;
        border-color: var(--warning-color);
      }
      .backdrop {
        position: fixed;
        inset: 0;
        background: rgba(0, 0, 0, 0.4);
        display: flex;
        align-items: center;
        justify-content: center;
        z-index: 10;
      }
      .dialog {
        width: min(520px, 92vw);
        max-height: 85vh;
        display: flex;
        flex-direction: column;
        gap: 10px;
      }
      .picker-list {
        overflow-y: auto;
        max-height: 40vh;
        display: flex;
        flex-direction: column;
      }
      .item {
        width: 100%;
        text-align: left;
        border-radius: 6px;
      }
      .item:hover {
        background: var(--secondary-background-color);
      }
      .import-text {
        min-height: 40px;
        /* On a phone the buttons wrap below instead of squeezing the field. */
        flex: 1 1 220px;
      }
      .recipes {
        display: grid;
        grid-template-columns: repeat(auto-fill, minmax(160px, 1fr));
        gap: 12px;
      }
      .recipe {
        display: flex;
        flex-direction: column;
        align-items: stretch;
        text-align: left;
        padding: 0;
        overflow: hidden;
        gap: 6px;
      }
      .recipe img,
      .placeholder {
        width: 100%;
        aspect-ratio: 16 / 10;
        object-fit: cover;
        background: var(--secondary-background-color);
        display: flex;
        align-items: center;
        justify-content: center;
      }
      .recipe-name {
        font-weight: 500;
        padding: 0 12px;
      }
      .recipe .row {
        padding: 0 12px 12px;
      }
      .columns {
        display: grid;
        grid-template-columns: minmax(220px, 1fr) 2fr;
        gap: 24px;
      }
      .columns li {
        margin-bottom: 6px;
      }
      .form {
        display: flex;
        flex-direction: column;
        gap: 10px;
      }
      .form label {
        display: flex;
        flex-direction: column;
        gap: 4px;
      }
      .cooking {
        display: grid;
        grid-template-columns: 2fr 1fr;
        gap: 12px;
        align-items: start;
      }
      .side {
        display: flex;
        flex-direction: column;
        gap: 12px;
      }
      .step-card {
        display: flex;
        flex-direction: column;
        gap: 14px;
      }
      .step-text {
        font-size: clamp(20px, 3vw, 32px);
        line-height: 1.35;
        margin: 8px 0;
      }
      .progress {
        height: 6px;
        border-radius: 3px;
        background: var(--secondary-background-color);
        overflow: hidden;
      }
      .progress div {
        height: 100%;
        background: var(--primary-color);
      }
      button.big {
        padding: 12px 22px;
        font-size: 1.1em;
      }
      .chip.big {
        font-size: 1em;
        padding: 4px 12px;
      }
      .steps li {
        cursor: pointer;
        margin-bottom: 6px;
        color: var(--secondary-text-color);
      }
      .steps li.current {
        color: var(--primary-text-color);
        font-weight: 500;
      }
      .timer .time {
        font-variant-numeric: tabular-nums;
        font-size: 1.3em;
      }
      .timer.done .time {
        color: var(--error-color);
      }
      @media (max-width: 800px) {
        .cooking,
        .columns {
          grid-template-columns: 1fr;
        }
        .title {
          display: none;
        }
        nav {
          flex: 1;
        }
        .tab {
          flex: 1 1 0;
          min-width: 52px;
          flex-direction: column;
          gap: 2px;
          padding: 6px 2px 4px;
          font-size: 11px;
          justify-content: center;
        }
        .tab span {
          white-space: nowrap;
          overflow: hidden;
          text-overflow: ellipsis;
          max-width: 100%;
        }
        main {
          padding: 10px;
        }
        .week {
          grid-template-columns: 1fr;
        }
      }
    `]}};var C={ATTRIBUTE:1,CHILD:2,PROPERTY:3,BOOLEAN_ATTRIBUTE:4,EVENT:5,ELEMENT:6},ve=n=>(...t)=>({_$litDirective$:n,values:t}),F=class{constructor(t){}get _$AU(){return this._$AM._$AU}_$AT(t,e,s){this._$Ct=t,this._$AM=e,this._$Ci=s}_$AS(t,e){return this.update(t,e)}update(t,e){return this.render(...e)}};var{I:Mt}=nt,dt=n=>n;var pt=n=>n.strings===void 0,ht=()=>document.createComment(""),V=(n,t,e)=>{let s=n._$AA.parentNode,i=t===void 0?n._$AB:t._$AA;if(e===void 0){let r=s.insertBefore(ht(),i),a=s.insertBefore(ht(),i);e=new Mt(r,a,n,n.options)}else{let r=e._$AB.nextSibling,a=e._$AM,d=a!==n;if(d){let l;e._$AQ?.(n),e._$AM=n,e._$AP!==void 0&&(l=n._$AU)!==a._$AU&&e._$AP(l)}if(r!==i||d){let l=e._$AA;for(;l!==r;){let h=dt(l).nextSibling;dt(s).insertBefore(l,i),l=h}}}return e},M=(n,t,e=n)=>(n._$AI(t,e),n),Dt={},be=(n,t=Dt)=>n._$AH=t,ut=n=>n._$AH,$e=n=>{n._$AR(),n._$AA.remove()};var mt=ve(class extends F{constructor(n){if(super(n),n.type!==C.PROPERTY&&n.type!==C.ATTRIBUTE&&n.type!==C.BOOLEAN_ATTRIBUTE)throw Error("The `live` directive is not allowed on child or event bindings");if(!pt(n))throw Error("`live` bindings can only contain a single expression")}render(n){return n}update(n,[t]){if(t===w||t===c)return t;let e=n.element,s=n.name;if(n.type===C.PROPERTY){if(t===e[s])return w}else if(n.type===C.BOOLEAN_ATTRIBUTE){if(!!t===e.hasAttribute(s))return w}else if(n.type===C.ATTRIBUTE&&e.getAttribute(s)===t+"")return w;return be(n),t}});var _t=(n,t,e)=>{let s=new Map;for(let i=t;i<=e;i++)s.set(n[i],i);return s},Ne=ve(class extends F{constructor(n){if(super(n),n.type!==C.CHILD)throw Error("repeat() can only be used in text expressions")}dt(n,t,e){let s;e===void 0?e=t:t!==void 0&&(s=t);let i=[],r=[],a=0;for(let d of n)i[a]=s?s(d,a):a,r[a]=e(d,a),a++;return{values:r,keys:i}}render(n,t,e){return this.dt(n,t,e).values}update(n,[t,e,s]){let i=ut(n),{values:r,keys:a}=this.dt(t,e,s);if(!Array.isArray(i))return this.ut=a,r;let d=this.ut??=[],l=[],h,p,u=0,_=i.length-1,m=0,f=r.length-1;for(;u<=_&&m<=f;)if(i[u]===null)u++;else if(i[_]===null)_--;else if(d[u]===a[m])l[m]=M(i[u],r[m]),u++,m++;else if(d[_]===a[f])l[f]=M(i[_],r[f]),_--,f--;else if(d[u]===a[f])l[f]=M(i[u],r[f]),V(n,l[f+1],i[u]),u++,f--;else if(d[_]===a[m])l[m]=M(i[_],r[m]),V(n,i[u],i[_]),_--,m++;else if(h===void 0&&(h=_t(a,m,f),p=_t(d,u,_)),h.has(d[u]))if(h.has(d[_])){let A=p.get(a[m]),xe=A!==void 0?i[A]:null;if(xe===null){let Ue=V(n,i[u]);M(Ue,r[m]),l[m]=Ue}else l[m]=M(xe,r[m]),V(n,i[u],xe),i[A]=null;m++}else $e(i[_]),_--;else $e(i[u]),u++;for(;m<=f;){let A=V(n,l[f+1]);M(A,r[m]),l[m++]=A}for(;u<=_;){let A=i[u++];A!==null&&$e(A)}return this.ut=a,be(n,l),w}});var ye=class extends x{constructor(){super();this._add=async e=>{e.preventDefault();let s=this._text.trim();s&&(this._text="",await this._todo("add_item",{item:s}))};this._clearDone=()=>this._todo("remove_completed_items");this._fromPlan=async()=>{let e=g(this.hass),s=y(this.hass);this._busy=!0,this._error=void 0,this._note=void 0;try{let i=await v(this.hass,"generate_shopping_list",{start_date:b(s),end_date:b(P(s,6))});this._note=e("shopping_done",{n:i.items.length})}catch(i){this._error=$(i)}finally{this._busy=!1}};this._text="",this._busy=!1}static{this.properties={hass:{attribute:!1},data:{attribute:!1},_text:{state:!0},_error:{state:!0},_note:{state:!0},_busy:{state:!0}}}get _entity(){return this.data.entities.shopping_list}render(){let e=g(this.hass),s=this.data.shopping.filter(l=>!l.done),i=this.data.shopping.filter(l=>l.done),r=this.data.aisles.map(l=>({aisle:l,items:s.filter(h=>h.aisle===l)})).filter(l=>l.items.length),a=new Set(this.data.aisles),d=s.filter(l=>!a.has(l.aisle));return d.length&&r.push({aisle:"other",items:d}),o`
      ${this._error?o`<div class="banner error" role="alert">${this._error}</div>`:c}
      ${this._note?o`<div class="banner" role="status">${this._note}</div>`:c}
      <section class="card">
        <form class="row nowrap" @submit=${this._add}>
          <input
            class="grow"
            .value=${this._text}
            placeholder=${e("add_item")}
            aria-label=${e("add_item")}
            enterkeyhint="done"
            @input=${l=>this._text=l.target.value}
          />
          <button
            class="primary"
            type="submit"
            title=${e("add")}
            aria-label=${e("add")}
            ?disabled=${!this._text.trim()}
          >
            <ha-icon icon="mdi:plus"></ha-icon><span class="label">${e("add")}</span>
          </button>
        </form>
        ${!s.length&&!i.length?o`<div class="empty">
              <ha-icon icon="mdi:cart-outline"></ha-icon>
              <div>
                <b>${e("shopping_empty")}</b>
                <div class="muted">${e("shopping_empty_hint")}</div>
                <button class="primary" ?disabled=${this._busy} @click=${this._fromPlan}>
                  <ha-icon icon="mdi:cart-arrow-down"></ha-icon>${e("shopping_from_plan")}
                </button>
              </div>
            </div>`:c}
        ${s.length||i.length?o`<div class="row end">
              <button class="flat" ?disabled=${this._busy} @click=${this._fromPlan}>
                <ha-icon icon="mdi:cart-arrow-down"></ha-icon>${e("shopping_from_plan")}
              </button>
            </div>`:c}
        ${r.map(l=>o`<h4>${e(`aisle_${l.aisle}`)}</h4>
            <ul>
              ${Ne(l.items,h=>h.uid,h=>this._renderItem(h))}
            </ul>`)}
        ${i.length?o`<div class="row done-head">
                <h4 class="grow">${e("done_items")} (${i.length})</h4>
                <button class="flat" @click=${this._clearDone}>
                  <ha-icon icon="mdi:broom"></ha-icon>${e("clear_done")}
                </button>
              </div>
              <ul class="done">
                ${Ne(i,l=>l.uid,l=>this._renderItem(l))}
              </ul>`:c}
      </section>
    `}_renderItem(e){return o`<li>
      <label>
        <input type="checkbox" .checked=${mt(e.done)} @change=${()=>this._toggle(e)} />
        <span class=${e.done?"struck":""}>${e.summary}</span>
      </label>
      ${e.sources.length?o`<span class="muted small">${e.sources.join(", ")}</span>`:c}
    </li>`}async _todo(e,s={}){if(this._entity){this._error=void 0;try{await this.hass.callService("todo",e,s,{entity_id:this._entity})}catch(i){this._error=$(i)}}}_toggle(e){return this._todo("update_item",{item:e.uid,status:e.done?"needs_action":"completed"})}static{this.styles=[R,k`
      .banner {
        padding: 10px 14px;
        border-radius: 8px;
        margin-bottom: 12px;
      }
      h4 {
        margin: 16px 0 4px;
        color: var(--secondary-text-color);
        font-size: 0.85em;
        text-transform: uppercase;
        letter-spacing: 0.04em;
      }
      ul {
        list-style: none;
        margin: 0;
        padding: 0;
      }
      li {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 8px;
        padding: 6px 0;
        border-bottom: 1px solid var(--divider-color);
      }
      label {
        display: flex;
        align-items: center;
        gap: 10px;
        cursor: pointer;
      }
      input[type="checkbox"] {
        width: 20px;
        height: 20px;
      }
      .struck {
        text-decoration: line-through;
        color: var(--secondary-text-color);
      }
      .small {
        font-size: 0.85em;
      }
      .nowrap {
        flex-wrap: nowrap;
      }
      .nowrap input {
        min-width: 0;
      }
      @media (max-width: 600px) {
        .label {
          display: none;
        }
      }
      .end {
        justify-content: flex-end;
      }
      .done-head {
        align-items: center;
      }
      .empty {
        display: flex;
        gap: 12px;
        align-items: flex-start;
        margin-top: 16px;
      }
      .empty > ha-icon {
        --mdc-icon-size: 32px;
        color: var(--primary-color);
        flex: none;
      }
      .empty button {
        margin-top: 10px;
      }
      li label {
        min-height: 36px;
        flex: 1;
      }
      @media (pointer: coarse) {
        li label {
          min-height: 44px;
        }
        input[type="checkbox"] {
          width: 24px;
          height: 24px;
        }
      }
    `]}};var j=(n,t)=>{customElements.get(n)||customElements.define(n,t)};j("gustl-ask",ge);j("gustl-shopping",ye);j("gustl-panel",fe);j("gustl-meal-plan-card",ue);j("gustl-cooking-card",me);j("gustl-ask-card",_e);var we=window;we.customCards=we.customCards??[];var zt=(document.documentElement.lang||navigator.language).startsWith("de"),Ht=zt?[{type:"gustl-meal-plan-card",name:"Gustl \u2013 Essensplan",description:"Die n\xE4chsten Tage aus dem Gustl-Essensplan."},{type:"gustl-cooking-card",name:"Gustl \u2013 Kochmodus",description:"Aktueller Kochschritt mit Timern und Steuerung."},{type:"gustl-ask-card",name:"Gustl \u2013 Was koche ich?",description:"Vorschl\xE4ge aus Vorrat und Rezepten, KI-Ideen und Fehlendes auf die Einkaufsliste."}]:[{type:"gustl-meal-plan-card",name:"Gustl \u2013 Meal plan",description:"The next days of the Gustl meal plan."},{type:"gustl-cooking-card",name:"Gustl \u2013 Cooking mode",description:"The current cooking step with timers and controls."},{type:"gustl-ask-card",name:"Gustl \u2013 What to cook?",description:"Suggestions from pantry and recipes, AI ideas, missing items to the shopping list."}];for(let n of Ht)we.customCards.some(t=>t.type===n.type)||we.customCards.push({...n,preview:!0});
