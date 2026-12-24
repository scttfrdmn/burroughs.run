// Command host runs ../guest.wasm, a long job built by stock Go for wasip1, through burroughs.WASIP1Config.Start,
// and stays responsive while the job runs: it prints the job's progress as it arrives, pauses the job and resumes it,
// and cancels it at a deadline or on Ctrl-C.
package main

import (
	"context"
	"errors"
	"flag"
	"fmt"
	"log"
	"os"
	"os/signal"
	"strings"
	"time"

	"github.com/scttfrdmn/burroughs"
)

// progress is the guest's stdout: it hands every line the guest writes to the host's main goroutine. Each of the
// guest's fmt.Printf calls is one fd_write, and so one Write here.
type progress chan string

func (p progress) Write(b []byte) (int, error) {
	for line := range strings.Lines(string(b)) {
		p <- strings.TrimSuffix(line, "\n")
	}
	return len(b), nil
}

var errDeadline = errors.New("the job's deadline passed")

func main() {
	deadline := flag.Duration("deadline", time.Second, "how long the job may run after its second block")
	flag.Parse()

	wasm, err := os.ReadFile("../guest.wasm")
	if err != nil {
		log.Fatal(err)
	}

	// Ctrl-C cancels the job, whatever it is doing at the time.
	ctx, stopSignals := signal.NotifyContext(context.Background(), os.Interrupt)
	defer stopSignals()

	lines := make(progress, 64)
	p, err := burroughs.WASIP1Config{Args: []string{"primes"}, Stdout: lines}.Start(wasm)
	if err != nil {
		log.Fatal(err)
	}
	fmt.Println("Start returned: the job runs on a goroutine of its own")

	// ended is closed when _start returns by itself: the job finished, or trapped. Wait gives every caller the same
	// answer, so the host asks again for it below.
	ended := make(chan struct{})
	go func() {
		p.Wait()
		close(ended)
	}()

	// watch runs the job until ctx is done, and says why it stopped watching.
	watch := func(ctx context.Context) string {
		// 1. The job's first two lines, printed as they arrive.
		for range 2 {
			select {
			case line := <-lines:
				fmt.Println("job:", line)
			case <-ended:
				return "the job ended by itself"
			case <-ctx.Done():
				return context.Cause(ctx).Error()
			}
		}

		// 2. A pause. Stop holds the job at its next safepoint, while it computes block 2.
		if err := p.Stop(time.Second); err != nil {
			fmt.Println("Stop:", err) // the job is held all the same, and Resume is owed
		} else {
			fmt.Println("Stop: the job is held at a safepoint")
		}
		select {
		case line := <-lines:
			fmt.Println("unexpected, while stopped:", line)
		case <-time.After(300 * time.Millisecond):
			fmt.Println("while stopped: no progress for 300ms")
		case <-ctx.Done():
		}
		p.Resume()
		fmt.Println("Resume: the job goes on")

		// 3. One more block, and then the deadline starts.
		select {
		case line := <-lines:
			fmt.Println("job:", line)
		case <-ended:
			return "the job ended by itself"
		case <-ctx.Done():
			return context.Cause(ctx).Error()
		}
		ctx, cancel := context.WithTimeoutCause(ctx, *deadline, errDeadline)
		defer cancel()
		fmt.Printf("the job has %v more; Ctrl-C cancels it sooner\n", *deadline)

		// How many more blocks finish before the deadline depends on the machine, so they go to stderr.
		for {
			select {
			case line := <-lines:
				fmt.Fprintln(os.Stderr, "job:", line)
			case <-ended:
				return "the job ended by itself"
			case <-ctx.Done():
				return context.Cause(ctx).Error()
			}
		}
	}

	fmt.Println("stopped watching:", watch(ctx))

	// 4. Cancel. Close ends _start at its next safepoint and waits for it.
	fmt.Println("Close:", p.Close())
	code, err := p.Wait()
	fmt.Printf("Wait: exit code %d, err %v\n", code, err)
	fmt.Println("errors.Is(err, burroughs.ErrTerminated):", errors.Is(err, burroughs.ErrTerminated))
	fmt.Println("Stop after Close:", p.Stop(time.Second))
}
