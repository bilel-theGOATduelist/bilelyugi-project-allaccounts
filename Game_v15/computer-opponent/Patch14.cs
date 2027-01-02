using System; using System.Linq; using Mono.Cecil; using Mono.Cecil.Cil;
class P { static void Main(string[] a) { string src=a[0],dst=a[1];
	var r=new DefaultAssemblyResolver(); r.AddSearchDirectory(src); r.AddSearchDirectory(".");
	var rp=new ReaderParameters{AssemblyResolver=r};
	var eb=ModuleDefinition.ReadModule(src+"/ExecutorBase.dll",rp); //the v13 file: only the choice of cards is added
	var ai=eb.Types.Single(t=>t.Name=="GameAI"); var so=ai.Methods.Single(m=>m.Name=="OnSelectCard" && m.Parameters.Count==5); Console.WriteLine(so.FullName);
	var bb=ModuleDefinition.ReadModule("BilelBot.dll"); var ch=eb.Import(bb.Types.Single(t=>t.Name=="BilelBot").Methods.Single(m=>m.Name=="Min"));
	var p=so.Body.GetILProcessor(); var f=so.Body.Instructions[0];
	foreach(var ins in new[]{p.Create(OpCodes.Ldarg_2),p.Create(OpCodes.Ldarg_3),p.Create(OpCodes.Ldarg_S,so.Parameters[3]),p.Create(OpCodes.Call,ch),p.Create(OpCodes.Starg_S,so.Parameters[1])}) p.InsertBefore(f,ins);
	eb.Write(dst+"/ExecutorBase.dll"); } }
