using System; using System.Linq; using Mono.Cecil; using Mono.Cecil.Cil;
class P { static void Main(string[] a) { string src=a[0],dst=a[1];
	var r=new DefaultAssemblyResolver(); r.AddSearchDirectory(src); r.AddSearchDirectory(".");
	var rp=new ReaderParameters{AssemblyResolver=r};
	var eb=ModuleDefinition.ReadModule(src+"/ExecutorBase.dll",rp); int n=0;
	foreach(var t in eb.Types.Where(t=>t.Name=="ClientField")) foreach(var m in t.Methods.Where(m=>m.HasBody)) { var il=m.Body.Instructions;
		for(int i=1;i<il.Count;i++) if(il[i].OpCode==OpCodes.Newarr && il[i].Operand.ToString().EndsWith("ClientCard")) { Console.WriteLine(m.Name+" "+il[i-1]); int old=il[i-1].OpCode==OpCodes.Ldc_I4_7?12:il[i-1].OpCode==OpCodes.Ldc_I4_8?13:0; if(old==0) throw new Exception("unexpected"); il[i-1].OpCode=OpCodes.Ldc_I4; il[i-1].Operand=old; n++; } }
	if(n!=4) throw new Exception("arrays "+n); 	var wb=eb; var ai=wb.Types.Single(t=>t.Name=="GameAI"); var so=ai.Methods.Single(m=>m.Name=="OnSelectOption"); Console.WriteLine(so.FullName);
	var bb=ModuleDefinition.ReadModule("BilelBot.dll"); var ch=wb.Import(bb.Types.Single(t=>t.Name=="BilelBot").Methods.Single(m=>m.Name=="Choose"));
	var p=so.Body.GetILProcessor(); var f=so.Body.Instructions[0]; so.Body.InitLocals=true; var v=new VariableDefinition(wb.TypeSystem.Int32); so.Body.Variables.Add(v);
	foreach(var ins in new[]{p.Create(OpCodes.Ldarg_1),p.Create(OpCodes.Call,ch),p.Create(OpCodes.Stloc,v),p.Create(OpCodes.Ldloc,v),p.Create(OpCodes.Ldc_I4_M1),p.Create(OpCodes.Beq,f),p.Create(OpCodes.Ldloc,v),p.Create(OpCodes.Ret)}) p.InsertBefore(f,ins);
	eb.Write(dst+"/ExecutorBase.dll"); } }
