var j=globalThis,B=j.ShadowRoot&&(j.ShadyCSS===void 0||j.ShadyCSS.nativeShadow)&&"adoptedStyleSheets"in Document.prototype&&"replace"in CSSStyleSheet.prototype,te=Symbol(),ge=new WeakMap,D=class{constructor(e,t,s){if(this._$cssResult$=!0,s!==te)throw Error("CSSResult is not constructable. Use `unsafeCSS` or `css` instead.");this.cssText=e,this.t=t}get styleSheet(){let e=this.o,t=this.t;if(B&&e===void 0){let s=t!==void 0&&t.length===1;s&&(e=ge.get(t)),e===void 0&&((this.o=e=new CSSStyleSheet).replaceSync(this.cssText),s&&ge.set(t,e))}return e}toString(){return this.cssText}},ve=r=>new D(typeof r=="string"?r:r+"",void 0,te),x=(r,...e)=>{let t=r.length===1?r[0]:e.reduce((s,i,n)=>s+(o=>{if(o._$cssResult$===!0)return o.cssText;if(typeof o=="number")return o;throw Error("Value passed to 'css' function must be a 'css' function result: "+o+". Use 'unsafeCSS' to pass non-literal values, but take care to ensure page security.")})(i)+r[n+1],r[0]);return new D(t,r,te)},fe=(r,e)=>{if(B)r.adoptedStyleSheets=e.map(t=>t instanceof CSSStyleSheet?t:t.styleSheet);else for(let t of e){let s=document.createElement("style"),i=j.litNonce;i!==void 0&&s.setAttribute("nonce",i),s.textContent=t.cssText,r.appendChild(s)}},se=B?r=>r:r=>r instanceof CSSStyleSheet?(e=>{let t="";for(let s of e.cssRules)t+=s.cssText;return ve(t)})(r):r;var{is:ze,defineProperty:Oe,getOwnPropertyDescriptor:Ne,getOwnPropertyNames:Le,getOwnPropertySymbols:Ue,getPrototypeOf:Ie}=Object,K=globalThis,$e=K.trustedTypes,We=$e?$e.emptyScript:"",je=K.reactiveElementPolyfillSupport,H=(r,e)=>r,ie={toAttribute(r,e){switch(e){case Boolean:r=r?We:null;break;case Object:case Array:r=r==null?r:JSON.stringify(r)}return r},fromAttribute(r,e){let t=r;switch(e){case Boolean:t=r!==null;break;case Number:t=r===null?null:Number(r);break;case Object:case Array:try{t=JSON.parse(r)}catch{t=null}}return t}},ye=(r,e)=>!ze(r,e),be={attribute:!0,type:String,converter:ie,reflect:!1,useDefault:!1,hasChanged:ye};Symbol.metadata??=Symbol("metadata"),K.litPropertyMetadata??=new WeakMap;var $=class extends HTMLElement{static addInitializer(e){this._$Ei(),(this.l??=[]).push(e)}static get observedAttributes(){return this.finalize(),this._$Eh&&[...this._$Eh.keys()]}static createProperty(e,t=be){if(t.state&&(t.attribute=!1),this._$Ei(),this.prototype.hasOwnProperty(e)&&((t=Object.create(t)).wrapped=!0),this.elementProperties.set(e,t),!t.noAccessor){let s=Symbol(),i=this.getPropertyDescriptor(e,s,t);i!==void 0&&Oe(this.prototype,e,i)}}static getPropertyDescriptor(e,t,s){let{get:i,set:n}=Ne(this.prototype,e)??{get(){return this[t]},set(o){this[t]=o}};return{get:i,set(o){let a=i?.call(this);n?.call(this,o),this.requestUpdate(e,a,s)},configurable:!0,enumerable:!0}}static getPropertyOptions(e){return this.elementProperties.get(e)??be}static _$Ei(){if(this.hasOwnProperty(H("elementProperties")))return;let e=Ie(this);e.finalize(),e.l!==void 0&&(this.l=[...e.l]),this.elementProperties=new Map(e.elementProperties)}static finalize(){if(this.hasOwnProperty(H("finalized")))return;if(this.finalized=!0,this._$Ei(),this.hasOwnProperty(H("properties"))){let t=this.properties,s=[...Le(t),...Ue(t)];for(let i of s)this.createProperty(i,t[i])}let e=this[Symbol.metadata];if(e!==null){let t=litPropertyMetadata.get(e);if(t!==void 0)for(let[s,i]of t)this.elementProperties.set(s,i)}this._$Eh=new Map;for(let[t,s]of this.elementProperties){let i=this._$Eu(t,s);i!==void 0&&this._$Eh.set(i,t)}this.elementStyles=this.finalizeStyles(this.styles)}static finalizeStyles(e){let t=[];if(Array.isArray(e)){let s=new Set(e.flat(1/0).reverse());for(let i of s)t.unshift(se(i))}else e!==void 0&&t.push(se(e));return t}static _$Eu(e,t){let s=t.attribute;return s===!1?void 0:typeof s=="string"?s:typeof e=="string"?e.toLowerCase():void 0}constructor(){super(),this._$Ep=void 0,this.isUpdatePending=!1,this.hasUpdated=!1,this._$Em=null,this._$Ev()}_$Ev(){this._$ES=new Promise(e=>this.enableUpdating=e),this._$AL=new Map,this._$E_(),this.requestUpdate(),this.constructor.l?.forEach(e=>e(this))}addController(e){(this._$EO??=new Set).add(e),this.renderRoot!==void 0&&this.isConnected&&e.hostConnected?.()}removeController(e){this._$EO?.delete(e)}_$E_(){let e=new Map,t=this.constructor.elementProperties;for(let s of t.keys())this.hasOwnProperty(s)&&(e.set(s,this[s]),delete this[s]);e.size>0&&(this._$Ep=e)}createRenderRoot(){let e=this.shadowRoot??this.attachShadow(this.constructor.shadowRootOptions);return fe(e,this.constructor.elementStyles),e}connectedCallback(){this.renderRoot??=this.createRenderRoot(),this.enableUpdating(!0),this._$EO?.forEach(e=>e.hostConnected?.())}enableUpdating(e){}disconnectedCallback(){this._$EO?.forEach(e=>e.hostDisconnected?.())}attributeChangedCallback(e,t,s){this._$AK(e,s)}_$ET(e,t){let s=this.constructor.elementProperties.get(e),i=this.constructor._$Eu(e,s);if(i!==void 0&&s.reflect===!0){let n=(s.converter?.toAttribute!==void 0?s.converter:ie).toAttribute(t,s.type);this._$Em=e,n==null?this.removeAttribute(i):this.setAttribute(i,n),this._$Em=null}}_$AK(e,t){let s=this.constructor,i=s._$Eh.get(e);if(i!==void 0&&this._$Em!==i){let n=s.getPropertyOptions(i),o=typeof n.converter=="function"?{fromAttribute:n.converter}:n.converter?.fromAttribute!==void 0?n.converter:ie;this._$Em=i;let a=o.fromAttribute(t,n.type);this[i]=a??this._$Ej?.get(i)??a,this._$Em=null}}requestUpdate(e,t,s,i=!1,n){if(e!==void 0){let o=this.constructor;if(i===!1&&(n=this[e]),s??=o.getPropertyOptions(e),!((s.hasChanged??ye)(n,t)||s.useDefault&&s.reflect&&n===this._$Ej?.get(e)&&!this.hasAttribute(o._$Eu(e,s))))return;this.C(e,t,s)}this.isUpdatePending===!1&&(this._$ES=this._$EP())}C(e,t,{useDefault:s,reflect:i,wrapped:n},o){s&&!(this._$Ej??=new Map).has(e)&&(this._$Ej.set(e,o??t??this[e]),n!==!0||o!==void 0)||(this._$AL.has(e)||(this.hasUpdated||s||(t=void 0),this._$AL.set(e,t)),i===!0&&this._$Em!==e&&(this._$Eq??=new Set).add(e))}async _$EP(){this.isUpdatePending=!0;try{await this._$ES}catch(t){Promise.reject(t)}let e=this.scheduleUpdate();return e!=null&&await e,!this.isUpdatePending}scheduleUpdate(){return this.performUpdate()}performUpdate(){if(!this.isUpdatePending)return;if(!this.hasUpdated){if(this.renderRoot??=this.createRenderRoot(),this._$Ep){for(let[i,n]of this._$Ep)this[i]=n;this._$Ep=void 0}let s=this.constructor.elementProperties;if(s.size>0)for(let[i,n]of s){let{wrapped:o}=n,a=this[i];o!==!0||this._$AL.has(i)||a===void 0||this.C(i,void 0,n,a)}}let e=!1,t=this._$AL;try{e=this.shouldUpdate(t),e?(this.willUpdate(t),this._$EO?.forEach(s=>s.hostUpdate?.()),this.update(t)):this._$EM()}catch(s){throw e=!1,this._$EM(),s}e&&this._$AE(t)}willUpdate(e){}_$AE(e){this._$EO?.forEach(t=>t.hostUpdated?.()),this.hasUpdated||(this.hasUpdated=!0,this.firstUpdated(e)),this.updated(e)}_$EM(){this._$AL=new Map,this.isUpdatePending=!1}get updateComplete(){return this.getUpdateComplete()}getUpdateComplete(){return this._$ES}shouldUpdate(e){return!0}update(e){this._$Eq&&=this._$Eq.forEach(t=>this._$ET(t,this[t])),this._$EM()}updated(e){}firstUpdated(e){}};$.elementStyles=[],$.shadowRootOptions={mode:"open"},$[H("elementProperties")]=new Map,$[H("finalized")]=new Map,je?.({ReactiveElement:$}),(K.reactiveElementVersions??=[]).push("2.1.2");var de=globalThis,we=r=>r,q=de.trustedTypes,xe=q?q.createPolicy("lit-html",{createHTML:r=>r}):void 0,Te="$lit$",w=`lit$${Math.random().toFixed(9).slice(2)}$`,Pe="?"+w,Be=`<${Pe}>`,S=document,z=()=>S.createComment(""),O=r=>r===null||typeof r!="object"&&typeof r!="function",he=Array.isArray,Ke=r=>he(r)||typeof r?.[Symbol.iterator]=="function",re=`[ 	
\f\r]`,M=/<(?:(!--|\/[^a-zA-Z])|(\/?[a-zA-Z][^>\s]*)|(\/?$))/g,ke=/-->/g,Ae=/>/g,k=RegExp(`>|${re}(?:([^\\s"'>=/]+)(${re}*=${re}*(?:[^ 	
\f\r"'\`<>=]|("|')|))|$)`,"g"),Se=/'/g,Ee=/"/g,Re=/^(?:script|style|textarea|title)$/i,pe=r=>(e,...t)=>({_$litType$:r,strings:e,values:t}),c=pe(1),rt=pe(2),nt=pe(3),E=Symbol.for("lit-noChange"),d=Symbol.for("lit-nothing"),Ce=new WeakMap,A=S.createTreeWalker(S,129);function De(r,e){if(!he(r)||!r.hasOwnProperty("raw"))throw Error("invalid template strings array");return xe!==void 0?xe.createHTML(e):e}var qe=(r,e)=>{let t=r.length-1,s=[],i,n=e===2?"<svg>":e===3?"<math>":"",o=M;for(let a=0;a<t;a++){let l=r[a],h,p,u=-1,f=0;for(;f<l.length&&(o.lastIndex=f,p=o.exec(l),p!==null);)f=o.lastIndex,o===M?p[1]==="!--"?o=ke:p[1]!==void 0?o=Ae:p[2]!==void 0?(Re.test(p[2])&&(i=RegExp("</"+p[2],"g")),o=k):p[3]!==void 0&&(o=k):o===k?p[0]===">"?(o=i??M,u=-1):p[1]===void 0?u=-2:(u=o.lastIndex-p[2].length,h=p[1],o=p[3]===void 0?k:p[3]==='"'?Ee:Se):o===Ee||o===Se?o=k:o===ke||o===Ae?o=M:(o=k,i=void 0);let y=o===k&&r[a+1].startsWith("/>")?" ":"";n+=o===M?l+Be:u>=0?(s.push(h),l.slice(0,u)+Te+l.slice(u)+w+y):l+w+(u===-2?a:y)}return[De(r,n+(r[t]||"<?>")+(e===2?"</svg>":e===3?"</math>":"")),s]},N=class r{constructor({strings:e,_$litType$:t},s){let i;this.parts=[];let n=0,o=0,a=e.length-1,l=this.parts,[h,p]=qe(e,t);if(this.el=r.createElement(h,s),A.currentNode=this.el.content,t===2||t===3){let u=this.el.content.firstChild;u.replaceWith(...u.childNodes)}for(;(i=A.nextNode())!==null&&l.length<a;){if(i.nodeType===1){if(i.hasAttributes())for(let u of i.getAttributeNames())if(u.endsWith(Te)){let f=p[o++],y=i.getAttribute(u).split(w),W=/([.?@])?(.*)/.exec(f);l.push({type:1,index:n,name:W[2],strings:y,ctor:W[1]==="."?oe:W[1]==="?"?ae:W[1]==="@"?ce:P}),i.removeAttribute(u)}else u.startsWith(w)&&(l.push({type:6,index:n}),i.removeAttribute(u));if(Re.test(i.tagName)){let u=i.textContent.split(w),f=u.length-1;if(f>0){i.textContent=q?q.emptyScript:"";for(let y=0;y<f;y++)i.append(u[y],z()),A.nextNode(),l.push({type:2,index:++n});i.append(u[f],z())}}}else if(i.nodeType===8)if(i.data===Pe)l.push({type:2,index:n});else{let u=-1;for(;(u=i.data.indexOf(w,u+1))!==-1;)l.push({type:7,index:n}),u+=w.length-1}n++}}static createElement(e,t){let s=S.createElement("template");return s.innerHTML=e,s}};function T(r,e,t=r,s){if(e===E)return e;let i=s!==void 0?t._$Co?.[s]:t._$Cl,n=O(e)?void 0:e._$litDirective$;return i?.constructor!==n&&(i?._$AO?.(!1),n===void 0?i=void 0:(i=new n(r),i._$AT(r,t,s)),s!==void 0?(t._$Co??=[])[s]=i:t._$Cl=i),i!==void 0&&(e=T(r,i._$AS(r,e.values),i,s)),e}var ne=class{constructor(e,t){this._$AV=[],this._$AN=void 0,this._$AD=e,this._$AM=t}get parentNode(){return this._$AM.parentNode}get _$AU(){return this._$AM._$AU}u(e){let{el:{content:t},parts:s}=this._$AD,i=(e?.creationScope??S).importNode(t,!0);A.currentNode=i;let n=A.nextNode(),o=0,a=0,l=s[0];for(;l!==void 0;){if(o===l.index){let h;l.type===2?h=new L(n,n.nextSibling,this,e):l.type===1?h=new l.ctor(n,l.name,l.strings,this,e):l.type===6&&(h=new le(n,this,e)),this._$AV.push(h),l=s[++a]}o!==l?.index&&(n=A.nextNode(),o++)}return A.currentNode=S,i}p(e){let t=0;for(let s of this._$AV)s!==void 0&&(s.strings!==void 0?(s._$AI(e,s,t),t+=s.strings.length-2):s._$AI(e[t])),t++}},L=class r{get _$AU(){return this._$AM?._$AU??this._$Cv}constructor(e,t,s,i){this.type=2,this._$AH=d,this._$AN=void 0,this._$AA=e,this._$AB=t,this._$AM=s,this.options=i,this._$Cv=i?.isConnected??!0}get parentNode(){let e=this._$AA.parentNode,t=this._$AM;return t!==void 0&&e?.nodeType===11&&(e=t.parentNode),e}get startNode(){return this._$AA}get endNode(){return this._$AB}_$AI(e,t=this){e=T(this,e,t),O(e)?e===d||e==null||e===""?(this._$AH!==d&&this._$AR(),this._$AH=d):e!==this._$AH&&e!==E&&this._(e):e._$litType$!==void 0?this.$(e):e.nodeType!==void 0?this.T(e):Ke(e)?this.k(e):this._(e)}O(e){return this._$AA.parentNode.insertBefore(e,this._$AB)}T(e){this._$AH!==e&&(this._$AR(),this._$AH=this.O(e))}_(e){this._$AH!==d&&O(this._$AH)?this._$AA.nextSibling.data=e:this.T(S.createTextNode(e)),this._$AH=e}$(e){let{values:t,_$litType$:s}=e,i=typeof s=="number"?this._$AC(e):(s.el===void 0&&(s.el=N.createElement(De(s.h,s.h[0]),this.options)),s);if(this._$AH?._$AD===i)this._$AH.p(t);else{let n=new ne(i,this),o=n.u(this.options);n.p(t),this.T(o),this._$AH=n}}_$AC(e){let t=Ce.get(e.strings);return t===void 0&&Ce.set(e.strings,t=new N(e)),t}k(e){he(this._$AH)||(this._$AH=[],this._$AR());let t=this._$AH,s,i=0;for(let n of e)i===t.length?t.push(s=new r(this.O(z()),this.O(z()),this,this.options)):s=t[i],s._$AI(n),i++;i<t.length&&(this._$AR(s&&s._$AB.nextSibling,i),t.length=i)}_$AR(e=this._$AA.nextSibling,t){for(this._$AP?.(!1,!0,t);e!==this._$AB;){let s=we(e).nextSibling;we(e).remove(),e=s}}setConnected(e){this._$AM===void 0&&(this._$Cv=e,this._$AP?.(e))}},P=class{get tagName(){return this.element.tagName}get _$AU(){return this._$AM._$AU}constructor(e,t,s,i,n){this.type=1,this._$AH=d,this._$AN=void 0,this.element=e,this.name=t,this._$AM=i,this.options=n,s.length>2||s[0]!==""||s[1]!==""?(this._$AH=Array(s.length-1).fill(new String),this.strings=s):this._$AH=d}_$AI(e,t=this,s,i){let n=this.strings,o=!1;if(n===void 0)e=T(this,e,t,0),o=!O(e)||e!==this._$AH&&e!==E,o&&(this._$AH=e);else{let a=e,l,h;for(e=n[0],l=0;l<n.length-1;l++)h=T(this,a[s+l],t,l),h===E&&(h=this._$AH[l]),o||=!O(h)||h!==this._$AH[l],h===d?e=d:e!==d&&(e+=(h??"")+n[l+1]),this._$AH[l]=h}o&&!i&&this.j(e)}j(e){e===d?this.element.removeAttribute(this.name):this.element.setAttribute(this.name,e??"")}},oe=class extends P{constructor(){super(...arguments),this.type=3}j(e){this.element[this.name]=e===d?void 0:e}},ae=class extends P{constructor(){super(...arguments),this.type=4}j(e){this.element.toggleAttribute(this.name,!!e&&e!==d)}},ce=class extends P{constructor(e,t,s,i,n){super(e,t,s,i,n),this.type=5}_$AI(e,t=this){if((e=T(this,e,t,0)??d)===E)return;let s=this._$AH,i=e===d&&s!==d||e.capture!==s.capture||e.once!==s.once||e.passive!==s.passive,n=e!==d&&(s===d||i);i&&this.element.removeEventListener(this.name,this,s),n&&this.element.addEventListener(this.name,this,e),this._$AH=e}handleEvent(e){typeof this._$AH=="function"?this._$AH.call(this.options?.host??this.element,e):this._$AH.handleEvent(e)}},le=class{constructor(e,t,s){this.element=e,this.type=6,this._$AN=void 0,this._$AM=t,this.options=s}get _$AU(){return this._$AM._$AU}_$AI(e){T(this,e)}};var Ve=de.litHtmlPolyfillSupport;Ve?.(N,L),(de.litHtmlVersions??=[]).push("3.3.3");var He=(r,e,t)=>{let s=t?.renderBefore??e,i=s._$litPart$;if(i===void 0){let n=t?.renderBefore??null;s._$litPart$=i=new L(e.insertBefore(z(),n),n,void 0,t??{})}return i._$AI(r),i};var ue=globalThis,v=class extends ${constructor(){super(...arguments),this.renderOptions={host:this},this._$Do=void 0}createRenderRoot(){let e=super.createRenderRoot();return this.renderOptions.renderBefore??=e.firstChild,e}update(e){let t=this.render();this.hasUpdated||(this.renderOptions.isConnected=this.isConnected),super.update(e),this._$Do=He(t,this.renderRoot,this.renderOptions)}connectedCallback(){super.connectedCallback(),this._$Do?.setConnected(!0)}disconnectedCallback(){super.disconnectedCallback(),this._$Do?.setConnected(!1)}render(){return E}};v._$litElement$=!0,v.finalized=!0,ue.litElementHydrateSupport?.({LitElement:v});var Fe=ue.litElementPolyfillSupport;Fe?.({LitElement:v});(ue.litElementVersions??=[]).push("4.2.2");var Ge="gustl";function g(r){let e=t=>String(t).padStart(2,"0");return`${r.getFullYear()}-${e(r.getMonth()+1)}-${e(r.getDate())}`}function R(r,e){let t=new Date(r);return t.setDate(t.getDate()+e),t}function me(r){let[e,t,s]=r.split("-").map(Number);return new Date(e,t-1,s)}var V=(r,e,t=7)=>r.callWS({type:"gustl/overview",start_date:e,days:t}),Me=(r,e,t)=>r.callWS({type:"gustl/recipe",recipe_id:e,...t?{servings:t}:{}});async function _(r,e,t={},s=!0){return(await r.callService(Ge,e,t,void 0,!1,s))?.response}function F(r,e){return r.connection.subscribeMessage(t=>e(t.changed),{type:"gustl/subscribe"})}function G(r,e,t){let s=[];return r.connection.subscribeMessage(i=>{i.type==="timers"?s=i.timers:i.event_type==="removed"?s=s.filter(n=>n.timer_id!==i.timer.timer_id):s=[...s.filter(n=>n.timer_id!==i.timer.timer_id),i.timer],t(s)},{type:"timer_list/item/subscribe",entity_id:e})}function Z(r,e=Date.now()){return r.status==="active"&&r.finishes_at?Math.max(0,(Date.parse(r.finishes_at)-e)/1e3):r.status==="paused"&&r.paused_remaining!==null?r.paused_remaining:0}function C(r){let e=Math.ceil(r),t=Math.floor(e/3600),s=Math.floor(e%3600/60),i=e%60,n=String(s).padStart(t?2:1,"0");return`${t?`${t}:`:""}${n}:${String(i).padStart(2,"0")}`}function b(r){return r&&typeof r=="object"&&"message"in r?String(r.message):String(r)}var Ze={week:"Woche",recipes:"Rezepte",cooking:"Kochen",breakfast:"Fr\xFChst\xFCck",lunch:"Mittagessen",dinner:"Abendessen",previous_week:"Vorherige Woche",next_week:"N\xE4chste Woche",today:"Heute",plan_week:"Woche planen",wishes:"W\xFCnsche (optional), z. B. \u201Emehr Fisch, Freitag Pizza\u201C",replan:"Geplante Mahlzeiten ersetzen",plan:"Planen",planning:"Plane \u2026",shopping_list:"Einkaufsliste erzeugen",shopping_done:"Einkaufsliste erstellt: {n} Eintr\xE4ge",planned:"{n} Mahlzeiten geplant",unfilled:"{n} Mahlzeiten konnten nicht geplant werden.",add_meal:"Mahlzeit hinzuf\xFCgen",choose_recipe:"Rezept w\xE4hlen",or_free_text:"\u2026 oder Freitext",save:"Speichern",cancel:"Abbrechen",remove:"Entfernen",cook:"Kochen",leftovers:"Reste",cook_double:"doppelt",cooked:"gekocht",search:"Suchen",no_recipes:"Noch keine Rezepte. Importiere eins \xFCber eine URL, aus Text oder lege es selbst an.",import:"Importieren",import_hint:"Rezept-URL oder Rezepttext",importing:"Importiere \u2026",new_recipe:"Neues Rezept",name:"Name",servings:"Portionen",ingredients:"Zutaten",ingredients_hint:"Eine Zutat pro Zeile, z. B. \u201E200 g Mehl\u201C",steps:"Zubereitung",steps_hint:"Ein Schritt pro Zeile",total_minutes:"Gesamtzeit (Minuten)",tags:"Schlagw\xF6rter (mit Komma getrennt)",delete:"L\xF6schen",delete_confirm:"Rezept \u201E{name}\u201C l\xF6schen?",back:"Zur\xFCck",minutes:"{n} Min.",source:"Quelle",start_cooking:"Kochen starten",not_cooking:"Gerade wird nichts gekocht.",todays_meals:"Heute geplant",step_of:"Schritt {n} von {total}",previous:"Zur\xFCck",next:"Weiter",start_timer:"Timer {time}",finish:"Fertig",stop:"Abbrechen",timers:"Timer",expiring:"Bald ablaufend",ago_never:"noch nie gekocht",error:"Fehler",next_meal:"N\xE4chste Mahlzeit",nothing_planned:"Nichts geplant",card_days:"Tage"},Je={week:"Week",recipes:"Recipes",cooking:"Cooking",breakfast:"Breakfast",lunch:"Lunch",dinner:"Dinner",previous_week:"Previous week",next_week:"Next week",today:"Today",plan_week:"Plan week",wishes:'Wishes (optional), e.g. "more fish, pizza on Friday"',replan:"Replace planned meals",plan:"Plan",planning:"Planning \u2026",shopping_list:"Generate shopping list",shopping_done:"Shopping list created: {n} items",planned:"{n} meals planned",unfilled:"{n} meals could not be planned.",add_meal:"Add meal",choose_recipe:"Choose recipe",or_free_text:"\u2026 or free text",save:"Save",cancel:"Cancel",remove:"Remove",cook:"Cook",leftovers:"Leftovers",cook_double:"double",cooked:"cooked",search:"Search",no_recipes:"No recipes yet. Import one from a URL or text, or create it yourself.",import:"Import",import_hint:"Recipe URL or recipe text",importing:"Importing \u2026",new_recipe:"New recipe",name:"Name",servings:"Servings",ingredients:"Ingredients",ingredients_hint:'One ingredient per line, e.g. "200 g flour"',steps:"Preparation",steps_hint:"One step per line",total_minutes:"Total time (minutes)",tags:"Tags (comma separated)",delete:"Delete",delete_confirm:'Delete the recipe "{name}"?',back:"Back",minutes:"{n} min",source:"Source",start_cooking:"Start cooking",not_cooking:"Nothing is being cooked.",todays_meals:"Planned today",step_of:"Step {n} of {total}",previous:"Back",next:"Next",start_timer:"Timer {time}",finish:"Done",stop:"Cancel",timers:"Timers",expiring:"Expiring soon",ago_never:"never cooked",error:"Error",next_meal:"Next meal",nothing_planned:"Nothing planned",card_days:"Days"};function m(r){let e=r?.language?.startsWith("de")?Ze:Je;return(t,s={})=>e[t].replace(/\{(\w+)\}/g,(i,n)=>String(s[n]??""))}function U(r,e,t="short"){return e.toLocaleDateString(r.language,{weekday:t,day:"numeric",month:"numeric"})}var J=x`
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
`;var I=class extends v{static{this.properties={hass:{attribute:!1},_config:{state:!0},_data:{state:!0},_error:{state:!0}}}setConfig(e){if(!e)throw new Error("Invalid configuration");this._config=e}get days(){return 1}connectedCallback(){super.connectedCallback(),this.hass&&!this._unsubscribe&&this._subscribe()}disconnectedCallback(){super.disconnectedCallback(),this._unsubscribe?.then(e=>e()).catch(()=>{}),this._unsubscribe=void 0}willUpdate(e){e.has("hass")&&this.hass&&!this._unsubscribe&&this.isConnected&&this._subscribe()}_subscribe(){this._unsubscribe=F(this.hass,()=>{window.clearTimeout(this._reloadHandle),this._reloadHandle=window.setTimeout(()=>this.load(),150)}),this._unsubscribe.catch(e=>this._error=b(e)),this.load()}async load(){try{let e=new Date;e.setHours(0,0,0,0),this._data=await V(this.hass,g(e),this.days),this._error=void 0}catch(e){this._error=b(e)}}getCardSize(){return 3}static{this.styles=[J,x`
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
    `]}},Q=class extends I{static getStubConfig(){return{days:3}}get days(){return Math.max(1,Math.min(14,this._config?.days??3))}getCardSize(){return 1+this.days}render(){if(!this._config)return d;let e=m(this.hass),t=this._data,s=new Date;return s.setHours(0,0,0,0),c`<ha-card>
      <div class="header">${this._config.title??e("week")}</div>
      ${this._error?c`<div class="error">${this._error}</div>`:d}
      ${t?Array.from({length:this.days},(i,n)=>{let o=R(s,n),a=g(o),l=t.meals.filter(h=>h.day===a);return c`<div class="day">
              <div class="day-title">${U(this.hass,o)}</div>
              <div>
                ${l.length?l.map(h=>c`<div class="meal">
                        <span class="slot">${e(h.slot)}</span>
                        <span>${h.title}${h.leftovers_from?` (${e("leftovers")})`:""}</span>
                      </div>`):c`<span class="muted">${e("nothing_planned")}</span>`}
              </div>
            </div>`}):d}
    </ha-card>`}},Y=class extends I{static{this.properties={...I.properties,_timers:{state:!0},_now:{state:!0}}}static getStubConfig(){return{}}constructor(){super(),this._timers=[],this._now=Date.now()}connectedCallback(){super.connectedCallback(),this._clock=window.setInterval(()=>{this._timers.some(e=>e.status==="active")&&(this._now=Date.now())},1e3)}disconnectedCallback(){super.disconnectedCallback(),window.clearInterval(this._clock),this._unsubscribeTimers?.then(e=>e()).catch(()=>{}),this._unsubscribeTimers=void 0,this._timerEntity=void 0}async load(){await super.load();let e=this._data?.entities.cooking_timers;e&&e!==this._timerEntity&&(this._timerEntity=e,this._unsubscribeTimers=G(this.hass,e,t=>{this._timers=t,this._now=Date.now()}))}_do(e,t,s=!0){_(this.hass,e,t,s).catch(i=>this._error=b(i))}render(){if(!this._config)return d;let e=m(this.hass),t=this._data?.cooking,s=this._timers.filter(a=>a.status==="active"||a.status==="paused"),i=c`<div class="header">${this._config.title??e("cooking")}</div>`;if(!t?.active||!t.steps||!t.step){let a=this._data?.meals.find(l=>l.recipe_id&&l.status==="planned"&&!l.leftovers_from);return c`<ha-card>
        ${i}
        ${this._error?c`<div class="error">${this._error}</div>`:d}
        <div class="muted">${e("not_cooking")}</div>
        ${a?c`<div class="row">
              <span class="grow">${e(a.slot)}: ${a.title}</span>
              <button class="primary" @click=${()=>this._do("start_cooking",{date:a.day,slot:a.slot})}>
                <ha-icon icon="mdi:chef-hat"></ha-icon>${e("cook")}
              </button>
            </div>`:d}
      </ha-card>`}let n=t.steps[t.step-1],o=t.total_steps??t.steps.length;return c`<ha-card>
      ${i}
      ${this._error?c`<div class="error">${this._error}</div>`:d}
      <div class="row muted">
        <b class="grow">${t.recipe}</b>
        <span>${e("step_of",{n:t.step,total:o})}</span>
      </div>
      <div class="progress"><div style="width:${100*t.step/(o||1)}%"></div></div>
      <div class="step">${n.text}</div>
      ${s.map(a=>c`<div class="row">
          <ha-icon icon="mdi:timer-outline"></ha-icon>
          <span class="grow">${a.name??""}</span>
          <span class="time">${C(Z(a,this._now))}</span>
        </div>`)}
      <div class="row">
        <button ?disabled=${t.step<=1} @click=${()=>this._do("cooking_step",{action:"previous"})}>
          <ha-icon icon="mdi:chevron-left"></ha-icon>
        </button>
        ${n.duration_s?c`<button @click=${()=>this._do("start_cooking_timer",{})}>
              <ha-icon icon="mdi:timer-play-outline"></ha-icon>${C(n.duration_s)}
            </button>`:d}
        <span class="grow"></span>
        ${t.step<o?c`<button class="primary" @click=${()=>this._do("cooking_step",{action:"next"})}>
              ${e("next")}<ha-icon icon="mdi:chevron-right"></ha-icon>
            </button>`:c`<button class="primary" @click=${()=>this._do("finish_cooking",{cooked:!0},!1)}>
              <ha-icon icon="mdi:check"></ha-icon>${e("finish")}
            </button>`}
      </div>
    </ha-card>`}};var Qe=r=>({name:"",servings:r,ingredients:"",steps:"",total_minutes:"",tags:""}),X=class extends v{constructor(){super();this._onKey=t=>{t.key==="Escape"&&this._picker&&(this._picker=void 0)};this._planWeek=()=>{let t=m(this.hass);this._run(async()=>{let s=await _(this.hass,"generate_plan",{start_date:g(this._start),days:7,overwrite:this._replan,...this._wishes.trim()?{wishes:this._wishes.trim()}:{}});this._showPlan=!1,this._message=t("planned",{n:s.meals.length})+(s.unfilled.length?" "+t("unfilled",{n:s.unfilled.length}):"")})};this._generateShopping=()=>{let t=m(this.hass);this._run(async()=>{let s=await _(this.hass,"generate_shopping_list",{start_date:g(this._start),end_date:g(R(this._start,6))});this._message=t("shopping_done",{n:s.items.length})})};this._import=()=>{let t=this._importText.trim(),s=/^https?:\/\/\S+$/i.test(t);this._run(async()=>{let i=await _(this.hass,"import_recipe",s?{url:t}:{text:t});this._importText="",await this._openRecipe(i.recipe.id)})};this._tab="week",this._start=new Date,this._start.setHours(0,0,0,0),this._query="",this._importText="",this._wishes="",this._replan=!1,this._showPlan=!1,this._busy=!1,this._timers=[],this._now=Date.now()}static{this.properties={hass:{attribute:!1},narrow:{type:Boolean},_tab:{state:!0},_start:{state:!0},_data:{state:!0},_recipe:{state:!0},_servings:{state:!0},_query:{state:!0},_picker:{state:!0},_draft:{state:!0},_importText:{state:!0},_wishes:{state:!0},_replan:{state:!0},_showPlan:{state:!0},_busy:{state:!0},_message:{state:!0},_error:{state:!0},_timers:{state:!0},_now:{state:!0}}}connectedCallback(){super.connectedCallback(),window.addEventListener("keydown",this._onKey),this._clock=window.setInterval(()=>{this._timers.some(t=>t.status==="active")&&(this._now=Date.now())},1e3),this.hass&&this._subscribe()}disconnectedCallback(){super.disconnectedCallback(),window.removeEventListener("keydown",this._onKey),window.clearInterval(this._clock),this._unsubscribe?.then(t=>t()).catch(()=>{}),this._unsubscribeTimers?.then(t=>t()).catch(()=>{}),this._unsubscribe=void 0,this._unsubscribeTimers=void 0,this._timerEntity=void 0}willUpdate(t){t.has("hass")&&this.hass&&!this._unsubscribe&&this._subscribe()}_subscribe(){this._unsubscribe=F(this.hass,()=>this._scheduleReload()),this._unsubscribe.catch(t=>this._error=b(t)),this._load()}_scheduleReload(){window.clearTimeout(this._reloadHandle),this._reloadHandle=window.setTimeout(()=>this._load(),150)}async _load(){try{this._data=await V(this.hass,g(this._start),7),this._error=void 0;let t=this._data.entities.cooking_timers;t&&t!==this._timerEntity&&(this._timerEntity=t,this._unsubscribeTimers=G(this.hass,t,s=>{this._timers=s,this._now=Date.now()})),this._recipe&&await this._openRecipe(this._recipe.id,this._servings)}catch(t){this._error=b(t)}}async _run(t,s){this._busy=!0,this._error=void 0,this._message=void 0;try{await t(),s&&(this._message=s)}catch(i){this._error=b(i)}finally{this._busy=!1}}render(){let t=m(this.hass),s=this._data?.cooking.active;return c`
      <div class="toolbar">
        <ha-menu-button .hass=${this.hass} .narrow=${this.narrow}></ha-menu-button>
        <div class="title">Gustl</div>
        <nav>
          ${["week","recipes","cooking"].map(i=>c`<button
              class="tab ${this._tab===i?"active":""}"
              @click=${()=>this._tab=i}
            >
              <ha-icon
                icon=${i==="week"?"mdi:calendar-week":i==="recipes"?"mdi:book-open-variant":s?"mdi:pot-steam":"mdi:chef-hat"}
              ></ha-icon>
              <span>${t(i)}</span>
            </button>`)}
        </nav>
      </div>
      <main>
        ${this._error?c`<div class="banner error">${this._error}</div>`:d}
        ${this._message?c`<div class="banner">${this._message}</div>`:d}
        ${this._data?this._tab==="week"?this._renderWeek(this._data):this._tab==="recipes"?this._renderRecipes(this._data):this._renderCooking(this._data):c`<p class="muted">…</p>`}
      </main>
      ${this._picker&&this._data?this._renderPicker(this._data,this._picker):d}
    `}_renderWeek(t){let s=m(this.hass),i=Array.from({length:7},(a,l)=>R(this._start,l)),n=g(new Date),o=new Map(t.meals.map(a=>[`${a.day}|${a.slot}`,a]));return c`
      <div class="row actions">
        <button class="flat" title=${s("previous_week")} @click=${()=>this._shift(-7)}>
          <ha-icon icon="mdi:chevron-left"></ha-icon>
        </button>
        <button @click=${()=>this._shift(0)}>${s("today")}</button>
        <button class="flat" title=${s("next_week")} @click=${()=>this._shift(7)}>
          <ha-icon icon="mdi:chevron-right"></ha-icon>
        </button>
        <span class="grow"></span>
        <button ?disabled=${this._busy} @click=${()=>this._showPlan=!this._showPlan}>
          <ha-icon icon="mdi:calendar-star"></ha-icon>${s("plan_week")}
        </button>
        <button ?disabled=${this._busy} @click=${this._generateShopping}>
          <ha-icon icon="mdi:cart-plus"></ha-icon>${s("shopping_list")}
        </button>
      </div>
      ${this._showPlan?c`<div class="card row plan">
            <input
              class="grow"
              .value=${this._wishes}
              placeholder=${s("wishes")}
              @input=${a=>this._wishes=a.target.value}
            />
            <label class="row">
              <input
                type="checkbox"
                .checked=${this._replan}
                @change=${a=>this._replan=a.target.checked}
              />${s("replan")}
            </label>
            <button class="primary" ?disabled=${this._busy} @click=${this._planWeek}>
              ${this._busy?s("planning"):s("plan")}
            </button>
          </div>`:d}
      ${t.expiring.length?c`<div class="card expiring">
            <ha-icon icon="mdi:calendar-alert"></ha-icon>
            <b>${s("expiring")}:</b>
            ${t.expiring.map(a=>a.due?`${a.summary} (${me(a.due).toLocaleDateString(this.hass.language)})`:a.summary).join(", ")}
          </div>`:d}
      <div class="week">
        ${i.map(a=>{let l=g(a);return c`<div class="day card ${l===n?"today":""}">
            <div class="day-title">${U(this.hass,a,"long")}</div>
            ${this._slotsFor(t,l).map(h=>this._renderSlot(l,h,o.get(`${l}|${h}`)))}
          </div>`})}
      </div>
    `}_slotsFor(t,s){let i=new Set(t.settings.slots);for(let n of t.meals)n.day===s&&i.add(n.slot);return["breakfast","lunch","dinner"].filter(n=>i.has(n))}_renderSlot(t,s,i){let n=m(this.hass);return i?c`<div class="slot ${i.status}">
      <div class="muted small">${n(s)}</div>
      <div class="meal-title">
        ${i.recipe_id?c`<a href="#" @click=${o=>{o.preventDefault(),this._tab="recipes",this._openRecipe(i.recipe_id)}}>${i.title}</a>`:i.title}
      </div>
      <div class="row small">
        ${i.leftovers_from?c`<span class="chip">${n("leftovers")}</span>`:d}
        ${i.cook_double?c`<span class="chip">${n("cook_double")}</span>`:d}
        ${i.status==="cooked"?c`<span class="chip">${n("cooked")}</span>`:d}
        <span class="grow"></span>
        ${i.recipe_id&&i.status==="planned"&&!i.leftovers_from?c`<button class="flat" title=${n("cook")} @click=${()=>this._startCooking({date:t,slot:s})}>
              <ha-icon icon="mdi:chef-hat"></ha-icon>
            </button>`:d}
        <button class="flat" title=${n("remove")} @click=${()=>this._run(()=>_(this.hass,"clear_meal",{date:t,slot:s},!1))}>
          <ha-icon icon="mdi:close"></ha-icon>
        </button>
      </div>
    </div>`:c`<button
        class="slot empty"
        @click=${()=>this._picker={day:t,slot:s,filter:"",title:""}}
      >
        <span class="muted">${n(s)}</span>
        <ha-icon icon="mdi:plus"></ha-icon>
      </button>`}_renderPicker(t,s){let i=m(this.hass),n=s.filter.toLocaleLowerCase(),o=t.recipes.filter(h=>h.name.toLocaleLowerCase().includes(n)),a=()=>this._picker=void 0,l=h=>this._run(async()=>{await _(this.hass,"set_meal",{date:s.day,slot:s.slot,...h}),a()});return c`<div class="backdrop" @click=${a}>
      <div class="dialog card" role="dialog" aria-modal="true" @click=${h=>h.stopPropagation()}>
        <h3>${U(this.hass,me(s.day),"long")} · ${i(s.slot)}</h3>
        <input
          class="full"
          placeholder=${i("search")}
          .value=${s.filter}
          @input=${h=>this._picker={...s,filter:h.target.value}}
        />
        <div class="picker-list">
          ${o.map(h=>c`<button class="flat item" @click=${()=>l({recipe_id:h.id})}>
              <span class="grow">${h.name}</span>
              ${h.total_minutes?c`<span class="muted">${i("minutes",{n:h.total_minutes})}</span>`:d}
            </button>`)}
        </div>
        <div class="row">
          <input
            class="grow"
            placeholder=${i("or_free_text")}
            .value=${s.title}
            @input=${h=>this._picker={...s,title:h.target.value}}
          />
          <button
            class="primary"
            ?disabled=${!s.title.trim()}
            @click=${()=>l({title:s.title.trim()})}
          >
            ${i("save")}
          </button>
        </div>
        <div class="row end"><button @click=${a}>${i("cancel")}</button></div>
      </div>
    </div>`}_shift(t){if(t===0){let s=new Date;s.setHours(0,0,0,0),this._start=s}else this._start=R(this._start,t);this._load()}_renderRecipes(t){if(this._recipe)return this._renderRecipe(this._recipe);if(this._draft)return this._renderDraft(this._draft);let s=m(this.hass),i=this._query.toLocaleLowerCase(),n=t.recipes.filter(o=>o.name.toLocaleLowerCase().includes(i)||o.tags.some(a=>a.toLocaleLowerCase().includes(i)));return c`
      <div class="card import">
        <div class="row">
          <textarea
            class="grow import-text"
            rows="1"
            placeholder=${s("import_hint")}
            .value=${this._importText}
            @input=${o=>this._importText=o.target.value}
          ></textarea>
          <button
            class="primary"
            ?disabled=${this._busy||!this._importText.trim()}
            @click=${this._import}
          >
            <ha-icon icon="mdi:web-plus"></ha-icon>
            ${this._busy?s("importing"):s("import")}
          </button>
          <button @click=${()=>this._draft=Qe(t.settings.household_size)}>
            <ha-icon icon="mdi:plus"></ha-icon>${s("new_recipe")}
          </button>
        </div>
      </div>
      <input
        class="full search"
        placeholder=${s("search")}
        .value=${this._query}
        @input=${o=>this._query=o.target.value}
      />
      ${t.recipes.length===0?c`<p class="muted">${s("no_recipes")}</p>`:d}
      <div class="recipes">
        ${n.map(o=>c`<button class="recipe card" @click=${()=>this._openRecipe(o.id)}>
            ${o.image_url?c`<img src=${o.image_url} alt="" loading="lazy" referrerpolicy="no-referrer" />`:c`<div class="placeholder"><ha-icon icon="mdi:silverware-fork-knife"></ha-icon></div>`}
            <div class="recipe-name">${o.name}</div>
            <div class="row small muted">
              ${o.total_minutes?s("minutes",{n:o.total_minutes}):d}
              ${o.tags.slice(0,3).map(a=>c`<span class="chip">${a}</span>`)}
            </div>
          </button>`)}
      </div>
    `}_renderRecipe(t){let s=m(this.hass),i=this._servings??t.servings_shown;return c`<div class="card detail">
      <div class="row">
        <button class="flat" @click=${()=>{this._recipe=void 0,this._servings=void 0}}>
          <ha-icon icon="mdi:arrow-left"></ha-icon>${s("back")}
        </button>
        <span class="grow"></span>
        <button class="primary" @click=${()=>this._startCooking({recipe_id:t.id,servings:i})}>
          <ha-icon icon="mdi:chef-hat"></ha-icon>${s("start_cooking")}
        </button>
        <button @click=${()=>this._delete(t)}>
          <ha-icon icon="mdi:delete-outline"></ha-icon>${s("delete")}
        </button>
      </div>
      <h2>${t.name}</h2>
      ${t.description?c`<p>${t.description}</p>`:d}
      <div class="row muted">
        ${t.total_minutes?c`<span>${s("minutes",{n:t.total_minutes})}</span>`:d}
        ${t.tags.map(n=>c`<span class="chip">${n}</span>`)}
        ${t.source.url?c`<a href=${t.source.url} target="_blank" rel="noreferrer">${s("source")}: ${t.source.name??t.source.url}</a>`:d}
      </div>
      <div class="columns">
        <section>
          <h3>${s("ingredients")}</h3>
          <div class="row">
            <button class="flat" ?disabled=${i<=1} @click=${()=>this._scale(t,i-1)}>
              <ha-icon icon="mdi:minus"></ha-icon>
            </button>
            <b>${i} ${s("servings")}</b>
            <button class="flat" @click=${()=>this._scale(t,i+1)}>
              <ha-icon icon="mdi:plus"></ha-icon>
            </button>
          </div>
          <ul>${t.ingredients_text.map(n=>c`<li>${n}</li>`)}</ul>
        </section>
        <section>
          <h3>${s("steps")}</h3>
          <ol>
            ${t.steps.map(n=>c`<li>
                ${n.text}
                ${n.duration_s?c`<span class="chip">⏱ ${C(n.duration_s)}</span>`:d}
                ${n.temperature_c?c`<span class="chip">🌡 ${n.temperature_c} °C</span>`:d}
              </li>`)}
          </ol>
        </section>
      </div>
      ${t.notes?c`<p class="muted">${t.notes}</p>`:d}
    </div>`}_renderDraft(t){let s=m(this.hass),i=n=>o=>{this._draft={...t,[n]:o.target.value}};return c`<div class="card form">
      <h2>${s("new_recipe")}</h2>
      <label>${s("name")}<input .value=${t.name} @input=${i("name")} /></label>
      <div class="row">
        <label>${s("servings")}<input type="number" min="1" .value=${String(t.servings)} @input=${i("servings")} /></label>
        <label>${s("total_minutes")}<input type="number" min="0" .value=${t.total_minutes} @input=${i("total_minutes")} /></label>
      </div>
      <label>${s("ingredients")}<textarea placeholder=${s("ingredients_hint")} .value=${t.ingredients} @input=${i("ingredients")}></textarea></label>
      <label>${s("steps")}<textarea placeholder=${s("steps_hint")} .value=${t.steps} @input=${i("steps")}></textarea></label>
      <label>${s("tags")}<input .value=${t.tags} @input=${i("tags")} /></label>
      <div class="row end">
        <button @click=${()=>this._draft=void 0}>${s("cancel")}</button>
        <button class="primary" ?disabled=${this._busy||!t.name.trim()} @click=${()=>this._saveDraft(t)}>
          ${s("save")}
        </button>
      </div>
    </div>`}async _openRecipe(t,s){try{this._recipe=await Me(this.hass,t,s),this._servings=this._recipe.servings_shown}catch(i){this._recipe=void 0,this._error=b(i)}}_scale(t,s){s<1||this._openRecipe(t.id,s)}_saveDraft(t){let s=i=>i.split(`
`).map(n=>n.trim()).filter(Boolean);this._run(async()=>{let i=await _(this.hass,"create_recipe",{name:t.name.trim(),servings:Number(t.servings)||1,ingredients:s(t.ingredients),steps:s(t.steps),tags:t.tags.split(",").map(n=>n.trim()).filter(Boolean),...t.total_minutes?{total_minutes:Number(t.total_minutes)}:{}});this._draft=void 0,await this._openRecipe(i.recipe.id)})}_delete(t){let s=m(this.hass);window.confirm(s("delete_confirm",{name:t.name}))&&this._run(async()=>{await _(this.hass,"delete_recipe",{recipe_id:t.id},!1),this._recipe=void 0})}_startCooking(t){this._run(async()=>{await _(this.hass,"start_cooking",t),this._tab="cooking"})}_renderCooking(t){let s=m(this.hass),i=t.cooking,n=this._renderTimers();if(!i.active||!i.steps||!i.step){let l=g(new Date),h=t.meals.filter(p=>p.day===l&&p.recipe_id);return c`<div class="card">
          <p class="muted">${s("not_cooking")}</p>
          ${h.length?c`<h3>${s("todays_meals")}</h3>
                ${h.map(p=>c`<div class="row">
                    <span class="grow">${s(p.slot)}: ${p.title}</span>
                    <button class="primary" @click=${()=>this._startCooking({date:p.day,slot:p.slot})}>
                      <ha-icon icon="mdi:chef-hat"></ha-icon>${s("cook")}
                    </button>
                  </div>`)}`:d}
        </div>
        ${n}`}let o=i.steps[i.step-1],a=l=>this._run(()=>_(this.hass,"cooking_step",l));return c`<div class="cooking">
      <div class="card step-card">
        <div class="row muted">
          <b class="grow">${i.recipe}</b>
          <span>${s("step_of",{n:i.step,total:i.total_steps??0})}</span>
        </div>
        <div class="progress"><div style="width:${100*i.step/(i.total_steps||1)}%"></div></div>
        ${o.group?c`<div class="muted">${o.group}</div>`:d}
        <p class="step-text">${o.text}</p>
        <div class="row">
          ${o.temperature_c?c`<span class="chip big">🌡 ${o.temperature_c} °C</span>`:d}
          ${o.duration_s?c`<button ?disabled=${this._busy} @click=${()=>this._run(()=>_(this.hass,"start_cooking_timer",{}))}>
                <ha-icon icon="mdi:timer-play-outline"></ha-icon>
                ${s("start_timer",{time:C(o.duration_s)})}
              </button>`:d}
        </div>
        <div class="row nav">
          <button class="big" ?disabled=${i.step<=1} @click=${()=>a({action:"previous"})}>
            <ha-icon icon="mdi:chevron-left"></ha-icon>${s("previous")}
          </button>
          <span class="grow"></span>
          ${i.step<(i.total_steps??0)?c`<button class="primary big" @click=${()=>a({action:"next"})}>
                ${s("next")}<ha-icon icon="mdi:chevron-right"></ha-icon>
              </button>`:c`<button class="primary big" @click=${()=>this._run(()=>_(this.hass,"finish_cooking",{cooked:!0},!1))}>
                <ha-icon icon="mdi:check"></ha-icon>${s("finish")}
              </button>`}
        </div>
      </div>
      <div class="side">
        ${n}
        <div class="card">
          <h3>${s("ingredients")} (${i.servings} ${s("servings")})</h3>
          <ul>${(i.ingredients??[]).map(l=>c`<li>${l}</li>`)}</ul>
        </div>
        <div class="card">
          <ol class="steps">
            ${i.steps.map((l,h)=>c`<li class=${h+1===i.step?"current":""} @click=${()=>a({step:h+1})}>
                ${l.text}
              </li>`)}
          </ol>
          <button class="flat" @click=${()=>this._run(()=>_(this.hass,"finish_cooking",{cooked:!1},!1))}>
            <ha-icon icon="mdi:close"></ha-icon>${s("stop")}
          </button>
        </div>
      </div>
    </div>`}_renderTimers(){let t=m(this.hass),s=this._timers.filter(o=>o.status==="active"||o.status==="paused");if(!s.length||!this._timerEntity)return d;let i=this._timerEntity,n=(o,a)=>this._run(()=>this.hass.callService("timer_list",o,{timer_id:a.timer_id},{entity_id:i}));return c`<div class="card timers">
      <h3>${t("timers")}</h3>
      ${s.map(o=>{let a=Z(o,this._now);return c`<div class="row timer ${a<=0?"done":""}">
          <span class="grow">${o.name??""}</span>
          <b class="time">${C(a)}</b>
          <button class="flat" @click=${()=>n(o.status==="paused"?"unpause_timer":"pause_timer",o)}>
            <ha-icon icon=${o.status==="paused"?"mdi:play":"mdi:pause"}></ha-icon>
          </button>
          <button class="flat" @click=${()=>n("cancel_timer",o)}>
            <ha-icon icon="mdi:close"></ha-icon>
          </button>
        </div>`})}
    </div>`}static{this.styles=[J,x`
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
      }
      .day-title {
        font-weight: 500;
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
      }
      .recipes {
        display: grid;
        grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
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
        .tab span {
          display: none;
        }
      }
    `]}};var _e=(r,e)=>{customElements.get(r)||customElements.define(r,e)};_e("gustl-panel",X);_e("gustl-meal-plan-card",Q);_e("gustl-cooking-card",Y);var ee=window;ee.customCards=ee.customCards??[];var Ye=(document.documentElement.lang||navigator.language).startsWith("de"),Xe=Ye?[{type:"gustl-meal-plan-card",name:"Gustl \u2013 Essensplan",description:"Die n\xE4chsten Tage aus dem Gustl-Essensplan."},{type:"gustl-cooking-card",name:"Gustl \u2013 Kochmodus",description:"Aktueller Kochschritt mit Timern und Steuerung."}]:[{type:"gustl-meal-plan-card",name:"Gustl \u2013 Meal plan",description:"The next days of the Gustl meal plan."},{type:"gustl-cooking-card",name:"Gustl \u2013 Cooking mode",description:"The current cooking step with timers and controls."}];for(let r of Xe)ee.customCards.some(e=>e.type===r.type)||ee.customCards.push({...r,preview:!0});
