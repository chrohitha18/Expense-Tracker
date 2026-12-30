const $ = id => document.getElementById(id);
let csrf = "", editId = null, items = [];
const money = value => new Intl.NumberFormat("en-IN", {style:"currency",currency:"INR"}).format(value/100);
const today = () => {const d=new Date(); return [d.getFullYear(), String(d.getMonth()+1).padStart(2,"0"),String(d.getDate()).padStart(2,"0")].join("-");};
function message(text, error=false){
  $("message").textContent=text; $("message").className=error?"error":""; $("message").hidden=!text;
}
async function api(path, method="GET", body){
  const response = await fetch("/api/"+path,{method, headers:{"Content-Type":"application/json","X-CSRF-Token":csrf},body:body===undefined?undefined:JSON.stringify(body)});
  const data=await response.json();
  if(!response.ok) throw new Error(data.error || "Request failed.");
  return data;
}
async function run(action){try{await action();}catch(error){message(error.message,true);}}
function data(form){return Object.fromEntries(new FormData(form));}
function show(user){
  $("auth").hidden=!!user; $("dashboard").hidden=!user; $("account").hidden=!user;
  $("username").textContent=user||"";
}
async function start(){
  const result=await api("session");csrf=result.csrf;show(result.username);
  if(result.username) await refresh();
}
async function authenticate(mode){
  const result=await api(mode,"POST",data($("auth-form")));csrf=result.csrf;
  $("auth-form").reset();show(result.username);message("");await refresh();
}
$("auth-form").addEventListener("submit",e=>{e.preventDefault();run(()=>authenticate("login"));});
$("register").onclick=()=>run(()=>{if($("auth-form").reportValidity()) return authenticate("register");});
$("logout").onclick=()=>run(async()=>{await api("logout","POST",{});resetForm();items=[];show(null);message("Signed out.");await start();});
function resetForm(){
  editId=null;$("transaction-form").reset();$("transaction-form").elements.date.value=today();
  $("form-heading").textContent="Add transaction";$("cancel").hidden=true;
}
$("cancel").onclick=resetForm;
$("transaction-form").onsubmit=e=>{e.preventDefault();run(async()=>{
  await api(editId?"transactions/"+editId:"transactions",editId?"PUT":"POST",data(e.target));
  message(editId?"Transaction updated.":"Transaction added.");resetForm();await refresh();
});};
$("budget-form").onsubmit=e=>{e.preventDefault();run(async()=>{
  await api("budget","POST",{...data(e.target),month:$("month").value});message("Budget saved.");await refresh();
});};
function cell(row,text,cls){const item=row.insertCell();item.textContent=text;if(cls)item.className=cls;return item;}
function renderRows(){
  $("transactions").replaceChildren();$("empty").hidden=items.length>0;
  for(const item of items){
    const row=$("transactions").insertRow();cell(row,item.title);cell(row,item.category);cell(row,item.date);
    cell(row,(item.kind==="expense"?"−":"+")+money(item.amount),item.kind);
    const controls=row.insertCell();
    const edit=document.createElement("button");edit.textContent="Edit";edit.className="secondary";
    edit.onclick=()=>{editId=item.id;for(const key of ["title","kind","category","date"])$("transaction-form").elements[key].value=item[key];$("transaction-form").elements.amount.value=item.amount/100;$("form-heading").textContent="Edit transaction";$("cancel").hidden=false;$("form-heading").scrollIntoView({behavior:"smooth"});};
    const remove=document.createElement("button");remove.textContent="Delete";remove.className="secondary";
    remove.onclick=()=>{if(confirm("Delete this transaction?"))run(async()=>{await api("transactions/"+item.id,"DELETE");if(editId===item.id)resetForm();message("Transaction deleted.");await refresh();});};
    controls.append(edit,remove);
  }
}
let refreshId=0;
async function refresh(){
  const requestId=++refreshId;
  const month=$("month").value;
  const params=new URLSearchParams({month,q:$("search").value,category:$("category").value,sort:$("sort").value,kind:$("type").value});
  const result=await api("transactions?"+params);
  if(requestId!==refreshId)return;
  items=result.items;renderRows();
  for(const key of ["income","expense","balance"]) $(key).textContent=money(result.summary[key]);
  const expense=result.summary.expense;
  $("budget-progress").value=result.budget?Math.min(100,expense/result.budget*100):0;
  $("budget-text").textContent=result.budget?money(expense)+" of "+money(result.budget)+(expense>result.budget?" · Over budget":expense>=result.budget*.8?" · Near limit":" · Within budget"):"Set a spending limit for this month.";
  const categories=$("categories");categories.replaceChildren();
  for(const [name,amount] of Object.entries(result.summary.categories).sort((a,b)=>b[1]-a[1])){
    const line=document.createElement("div");line.className="bar-row";const label=document.createElement("span");label.textContent=name;
    const bar=document.createElement("div");bar.className="bar";const fill=document.createElement("i");fill.style.width=(amount/expense*100)+"%";bar.append(fill);
    const value=document.createElement("span");value.textContent=money(amount);line.append(label,bar,value);categories.append(line);
  }
  if(!expense)categories.textContent="No expenses recorded for this month.";
}
$("month").value=today().slice(0,7);resetForm();
for(const id of ["month","category","sort","type","search"])$(id).addEventListener(id==="search"?"input":"change",()=>run(refresh));
run(start);
