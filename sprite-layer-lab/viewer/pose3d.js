'use strict';
// Local WebGL preview of the retained real 3D meshes; no remote libraries.
class Pose3DViewer {
  constructor() {
    this.panel=document.getElementById('scene-panel');this.canvas=document.getElementById('scene-canvas');this.status=document.getElementById('scene-status');this.cache=new Map();this.request=0;this.gl=null;this.key='';this.yaw=135;this.pitch=30;
    let drag=null;
    this.canvas.addEventListener('pointerdown',e=>{drag=[e.clientX,e.clientY,this.yaw,this.pitch];this.canvas.setPointerCapture(e.pointerId);});
    this.canvas.addEventListener('pointermove',e=>{if(!drag)return;this.yaw=drag[2]+(e.clientX-drag[0])*.5;this.pitch=Math.max(25,Math.min(65,drag[3]+(e.clientY-drag[1])*.25));this.draw();});
    this.canvas.addEventListener('pointerup',()=>{drag=null;});this.canvas.addEventListener('pointercancel',()=>{drag=null;});
    this.canvas.addEventListener('keydown',e=>{if(!['ArrowLeft','ArrowRight','ArrowUp','ArrowDown'].includes(e.key))return;e.preventDefault();e.stopPropagation();this.yaw+=(e.key==='ArrowRight'?15:e.key==='ArrowLeft'?-15:0);this.pitch=Math.max(25,Math.min(65,this.pitch+(e.key==='ArrowDown'?5:e.key==='ArrowUp'?-5:0)));this.draw();});
    document.getElementById('scene-reset').addEventListener('click',()=>{this.yaw=this.defaultYaw;this.pitch=30;this.draw();});
    document.getElementById('scene-wire').addEventListener('change',()=>this.draw());
    new ResizeObserver(()=>this.draw()).observe(this.canvas);
  }
  async get(path) {if(!this.cache.has(path))this.cache.set(path,fetch(path).then(r=>{if(!r.ok)throw new Error('HTTP '+r.status);return r.json();}));return this.cache.get(path);}
  init() {
    const gl=this.canvas.getContext('webgl',{alpha:false,antialias:true,preserveDrawingBuffer:true});if(!gl)throw new Error('WebGL unavailable');this.gl=gl;
    const shader=(type,source)=>{const s=gl.createShader(type);gl.shaderSource(s,source);gl.compileShader(s);if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw new Error(gl.getShaderInfoLog(s));return s;};
    const p=gl.createProgram();gl.attachShader(p,shader(gl.VERTEX_SHADER,'attribute vec3 position;attribute vec3 color;uniform vec4 rowX;uniform vec4 rowY;uniform vec4 rowZ;varying vec3 vColor;void main(){vec4 p=vec4(position,1.0);gl_Position=vec4(dot(p,rowX),dot(p,rowY),dot(p,rowZ),1.0);vColor=color;}'));
    gl.attachShader(p,shader(gl.FRAGMENT_SHADER,'precision mediump float;varying vec3 vColor;void main(){gl_FragColor=vec4(vColor,1.0);}'));gl.linkProgram(p);if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw new Error(gl.getProgramInfoLog(p));
    gl.useProgram(p);this.program=p;this.position=gl.getAttribLocation(p,'position');this.color=gl.getAttribLocation(p,'color');this.rows=['rowX','rowY','rowZ'].map(x=>gl.getUniformLocation(p,x));this.buffer=gl.createBuffer();this.lines=gl.createBuffer();gl.enable(gl.DEPTH_TEST);gl.clearColor(.93,.95,.93,1);
  }
  async update(version,frame,direction) {
    const token=++this.request;
    this.panel.hidden=!version?.scene_camera||!frame?.scene_mesh;if(this.panel.hidden)return;
    try {
      if(!this.gl)this.init();
      const [camera,data]=await Promise.all([this.get(new URL(version.scene_camera,location.href).href),this.get(new URL(frame.scene_mesh,location.href).href)]);if(token!==this.request)return;
      const key=version.id+'/'+direction;this.defaultYaw=camera.views[direction];if(this.key!==key){this.yaw=this.defaultYaw;this.pitch=30;this.key=key;}
      this.camera=camera;this.frame=frame;const vertices=[],lines=[];const light=[.35,-.4,.85];const ln=Math.hypot(...light);
      for(const part of data.parts)for(const face of part.faces){
        const v=face.map(i=>part.vertices[i]),a=v[1].map((x,i)=>x-v[0][i]),b=v[2].map((x,i)=>x-v[0][i]);const n=[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],nn=Math.hypot(...n);const shade=nn?.72+.28*Math.abs(n.reduce((s,x,i)=>s+x*light[i],0)/nn/ln):1;const rgb=part.color.map(x=>x*shade/255);
        for(const p of v)vertices.push(...p,...rgb);for(const i of [0,1,1,2,2,0])lines.push(...v[i],.12,.15,.18);
      }
      this.count=vertices.length/6;this.lineCount=lines.length/6;const gl=this.gl;gl.bindBuffer(gl.ARRAY_BUFFER,this.buffer);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(vertices),gl.STATIC_DRAW);gl.bindBuffer(gl.ARRAY_BUFFER,this.lines);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(lines),gl.STATIC_DRAW);
      this.canvas.dataset.frame=frame.id;this.canvas.dataset.version=version.id;this.canvas.dataset.direction=direction;this.draw();
    }catch(error){this.status.textContent='3D 檢視無法啟動：'+error.message+'。仍可用下方的線稿與色塊圖。';this.canvas.dataset.error=error.message;}
  }
  draw() {
    const gl=this.gl;if(!gl||!this.camera||this.panel.hidden||!this.count)return;
    const side=Math.max(64,Math.round((this.canvas.clientWidth||440)*Math.min(devicePixelRatio,2)));if(this.canvas.width!==side||this.canvas.height!==side){this.canvas.width=side;this.canvas.height=side;}gl.viewport(0,0,side,side);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
    const y=this.yaw*Math.PI/180,p=this.pitch*Math.PI/180,c=Math.cos(y),s=Math.sin(y),cp=Math.cos(p),sp=Math.sin(p);const k=2*this.camera.scale_px_per_unit/512,o=this.camera.origin;
    gl.uniform4fv(this.rows[0],[k*c,k*s,0,2*o[0]/512-1]);gl.uniform4fv(this.rows[1],[k*sp*s,-k*sp*c,k*cp,1-2*o[1]/512]);gl.uniform4fv(this.rows[2],[cp*s/5,-cp*c/5,-sp/5,0]);
    const bind=buffer=>{gl.bindBuffer(gl.ARRAY_BUFFER,buffer);gl.enableVertexAttribArray(this.position);gl.vertexAttribPointer(this.position,3,gl.FLOAT,false,24,0);gl.enableVertexAttribArray(this.color);gl.vertexAttribPointer(this.color,3,gl.FLOAT,false,24,12);};
    bind(this.buffer);gl.depthFunc(gl.LESS);gl.enable(gl.POLYGON_OFFSET_FILL);gl.polygonOffset(1,1);gl.drawArrays(gl.TRIANGLES,0,this.count);gl.disable(gl.POLYGON_OFFSET_FILL);
    if(document.getElementById('scene-wire').checked){bind(this.lines);gl.depthFunc(gl.LEQUAL);gl.drawArrays(gl.LINES,0,this.lineCount);}
    this.status.textContent=`${this.frame.id} · ${this.frame.phase} ｜ 自由視角 ${Math.round(this.yaw)}°／俯角 ${Math.round(this.pitch)}°`;this.canvas.dataset.rendered='true';
  }
}
window.Pose3DViewer=Pose3DViewer;
