// Command guest is a long job, an ordinary Go program built for GOOS=wasip1 GOARCH=wasm: it counts the primes below
// 100,000,000 by trial division, one block of 100,000 numbers at a time, and prints a line after each block.
//
// It never checks for cancellation, and it has nothing to check: no context, no signal, no flag. Its loops are plain
// Go, and stock Go's wasip1 port runs it on one thread. Whatever stops it has to stop it from outside.
package main

import "fmt"

const (
	block  = 100_000
	blocks = 1000
)

func main() {
	fmt.Printf("counting the primes below %d, in %d blocks\n", block*blocks, blocks)
	primes := 0
	for b := range blocks {
		for n := b * block; n < (b+1)*block; n++ {
			if isPrime(n) {
				primes++
			}
		}
		fmt.Printf("block %d of %d: %d primes below %d\n", b+1, blocks, primes, (b+1)*block)
	}
	fmt.Println("done")
}

func isPrime(n int) bool {
	if n < 2 {
		return false
	}
	if n%2 == 0 {
		return n == 2
	}
	for d := 3; d*d <= n; d += 2 {
		if n%d == 0 {
			return false
		}
	}
	return true
}
