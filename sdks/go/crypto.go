package kavachcrypto

// PolicyMode selects classical, hybrid-preferred, or pq-only algorithms.
type PolicyMode string

const (
	PolicyClassical       PolicyMode = "classical"
	PolicyHybridPreferred PolicyMode = "hybrid-preferred"
	PolicyPQOnly          PolicyMode = "pq-only"
)

// Config holds crypto-agility algorithm selections.
type Config struct {
	Policy       PolicyMode
	KemPrimary   string
	KemHybrid    string
	SigPrimary   string
	SigHybrid    string
}

// ActiveKEM returns the configured KEM algorithm identifier.
func (c Config) ActiveKEM() string {
	switch c.Policy {
	case PolicyPQOnly:
		return c.KemPrimary
	case PolicyClassical:
		return c.KemHybrid
	default:
		return c.KemHybrid + "+" + c.KemPrimary
	}
}
