namespace NsandaGest.Core.Invariants;

public sealed class InvariantException : Exception
{
    public string Code { get; }
    public InvariantException(string code, string message) : base(message) => Code = code;
}
