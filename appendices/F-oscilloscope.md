# Appendix F — Getting started with an oscilloscope

Nothing in this book needs an oscilloscope. Every build can be
proved with a multimeter, LEDs and patience, and the chapters are
written that way on purpose. But a scope is the first instrument
that shows you what a circuit is *doing* rather than what state it
ended in, and the day you get one, several chapters of this book
become things you can watch instead of things you take on trust:
switch bounce, a Schmitt trigger snapping, a 555 charging its
capacitor, a counter dividing.

This appendix is the on-ramp. It assumes the cheapest sensible
first scope — a two-channel USB scope driven by software on a
desktop or laptop computer — because that is the accessible
starting point: no screen or knobs of its own, a big display
borrowed from the computer, and captures you can save, annotate
and send to someone when a build misbehaves. The worked example
is the author's bench: a Hantek 6022BE running the open-source
OpenHantek6022 software on Arch Linux. Everything here applies to
any similar instrument; where a number is specific to that scope,
it says so.

## What a scope adds

A multimeter tells you a voltage. An LED tells you a logic level.
A logic probe tells you HIGH, LOW or pulsing. A scope tells you
**voltage against time** — the shape of a signal, how fast it
changes, and, with two channels, how two signals relate: which
edge came first, whether the output followed the input, how long
the delay between them was.

That second channel is why two channels is the minimum worth
buying. Most digital questions are relationship questions — clock
against data, input against output, reset against the first count
— and one channel cannot answer them.

## The USB-scope bargain, honestly

A USB scope trades hardware for software, and the trade has edges
you should know about before you trust a waveform:

- **Bandwidth.** The 6022BE is specified at 20 MHz. Bandwidth is
  not a wall, it is a slope: at the rated frequency a sine wave is
  already shown at about 71% of its true amplitude, and a square
  wave's edges are slowed to a rise time of roughly
  0.35 ÷ bandwidth — about 18 ns at 20 MHz. A 74HC gate switches
  faster than that, so this class of scope shows you *that* an
  edge happened and roughly when, never the edge's true shape.
  Propagation-delay measurements in nanoseconds are bench-scope
  work, which is why Chapter 9 proves carry delay by counting
  instead.
- **Sample rate.** The headline figure (48 MSa/s on the 6022BE)
  is a maximum, not a promise. OpenHantek6022 deliberately caps
  streaming at 30 MSa/s on one channel because the higher rate is
  unstable over USB, and less with both channels running. For a
  recognisable waveform you want at least five to ten samples per
  cycle, so a scope sampling at 15 MSa/s shows honest shapes up
  to roughly 1–3 MHz. Faster than that, you are looking at an
  alias — a false, slower pattern invented by undersampling —
  and the defence is to change the timebase and check the picture
  still makes sense.
- **Triggering in software.** A bench scope triggers in hardware
  and can wait indefinitely for one rare edge. A USB scope
  streams samples to the computer and finds the trigger in
  software, which is fine for repetitive signals and switch
  bounce, and can miss or mangle a one-off glitch. Treat a single
  strange capture as a hint, not evidence, until you have seen it
  twice.
- **Input range and coupling.** The 6022BE measures ±5 V directly
  at its BNC sockets, DC-coupled only; there is no hardware AC
  coupling to strip a DC level away. With the usual 10× probe
  that becomes ±50 V at the probe tip, which is why the probe
  setting matters (below). For logic work DC coupling is what
  you want anyway — the absolute level *is* the information.
- **Resolution.** 8 bits per channel: 256 voltage steps across
  the screen. Plenty for logic levels, coarse for measuring
  millivolts of ripple on a 5 V rail.

None of this makes a USB scope a toy. For everything this book
builds — signals from a fraction of a hertz to a few megahertz,
at 3.3 V and 5 V — it is genuinely sufficient, and its limits are
worth learning on an instrument that cost little enough to
experiment with.

## Safety: the ground clip is not a free lead

This is the one section to read before the first measurement,
because it is the one way a scope can hurt you or itself.

A multimeter floats: its two leads measure the difference between
two points, wherever they are. A scope does not float. Its probe
ground clips are connected to the scope's ground, which on a USB
scope is the computer's ground — and through a desktop computer
or a laptop charger, usually mains earth. Both channels share
that one ground.

Three rules follow:

1. **The ground clip goes on circuit ground, and nowhere else.**
   Clip it to any other point in an earthed circuit and you have
   shorted that point to earth through a thin wire. On a 5 V
   breadboard that means a dead supply rail and possibly a dead
   USB port; on anything mains-referenced it can mean a vaporised
   ground lead and an injury.
2. **Never probe mains or non-isolated circuits** with this kind
   of scope: no power-supply primary sides, no mains wiring, no
   "ground" inside a device that plugs into the wall without an
   isolating transformer. Differential probes and isolated scopes
   exist for that work; they are specialist tools, and nothing in
   this book needs them.
3. **Both ground clips are the same point.** Using two channels
   never means two different grounds. To measure *across*
   something — a resistor, a transistor — put both ground clips
   on circuit ground, probe each end with a channel, and use the
   software's math channel (CH1 − CH2) to subtract.

Everything in this book is low-voltage, battery-, USB- or
bench-supply-powered logic, which is exactly the safe territory:
ground clip on the ground rail, probe tip on the signal, and the
only thing left to get wrong is the measurement itself.

## Probes: half the instrument

The probe is not an accessory; it is part of the measuring
circuit, and it changes the circuit it touches.

- **Use 10×, and tell the software.** A switchable probe at 10×
  divides the signal by ten before it reaches the scope, raising
  the input resistance from 1 MΩ to about 10 MΩ and cutting the
  capacitance the circuit sees. That means less loading, cleaner
  edges and a tenfold larger safe voltage range. The cost is a
  smaller signal, which logic levels can afford. Set the probe
  factor in the software to match the switch on the probe, every
  time — a mismatch makes every voltage reading wrong by exactly
  ten, which is a special kind of confusing.
- **Compensate the probe.** The scope provides a calibration
  output — on the 6022BE, a 0–2 V square wave at 1 kHz. Clip the
  probe to it, ground clip to its ground, and adjust the small
  trimmer in the probe until the square wave's corners are
  square: rounded corners mean under-compensated, peaked corners
  over-compensated. Do this once per probe, and again if a
  waveform's edges look suspiciously soft or spiky.
- **Keep the ground lead short.** The usual 15 cm ground clip
  forms a loop that rings on fast edges, drawing overshoot that
  is not really on the board. For anything faster than a blink,
  use the spring ground tip that came with the probe, touching a
  ground point right beside the signal. If a waveform improves
  when you shorten the ground, the ringing was yours, not the
  circuit's.
- **Remember the probe loads the node.** Even at 10×, the probe
  adds megohms and picofarads. On a logic output that is nothing;
  on a crystal pin or a high-impedance RC node it changes the
  behaviour you came to measure — a fridge-light problem, where
  observing changes the thing observed. Probe the buffered
  output, not the
  oscillator's bare pins.

## The five controls that matter

Scope software offers dozens of settings. Five do nearly all the
work:

- **Volts per division** sets the vertical scale. For 5 V logic,
  1 or 2 V/div puts LOW and HIGH comfortably on screen; for
  3.3 V, 1 V/div. If the trace is clipped flat at the top or
  bottom of the screen, the scale is too small, not the signal
  too big — OpenHantek6022 turns the channel name red when the
  input clips, which is the software telling you the same thing.
- **Seconds per division** sets the time window. Start slow
  enough to see whole cycles — a 1 Hz clock wants about
  200 ms/div — then zoom in on the interesting edge.
- **Trigger level and edge** decide where the picture starts.
  The scope waits until the chosen channel crosses the trigger
  level in the chosen direction (rising or falling), then draws.
  For logic, set the level near half the supply — about 2.5 V on
  a 5 V circuit — so the trigger point is unambiguous. A trace
  that will not sit still is almost always a trigger level set
  outside the signal, or on noise.
- **Trigger mode.** *Auto* draws something even without a
  trigger, which is how you find a signal in the first place.
  *Normal* draws only when triggered, which is how you watch a
  repetitive signal steadily. *Single* captures one event and
  stops, which is how you catch switch bounce and other things
  that happen once.
- **Coupling.** DC, for logic, always — you want the true level.
  AC coupling (where hardware offers it) removes the DC level to
  magnify small variations, which is a power-supply-ripple tool,
  not a logic tool.

Automatic measurements — frequency, period, peak-to-peak voltage,
duty cycle — are worth using once the trace is stable and
unclipped, and worth distrusting until then. They measure the
picture, including its mistakes.

## First measurements, from this book's builds

In the order the book builds them, each one a signal you already
understand slowly, now visible:

1. **The calibration output.** Before any circuit: probe the
   scope's own 1 kHz square wave, compensate the probe, and
   practise volts/div, seconds/div and trigger level on a signal
   that cannot be wired wrong.
2. **The Schmitt snap (Chapter 2).** Channel 1 on the slowly
   rising input, channel 2 on the output. The input crawls, the
   output snaps, and the two thresholds the chapter derives —
   about 2.1 V rising, 1.3 V falling — become readings off a
   screen instead of arithmetic.
3. **Switch bounce (Chapter 10).** Single trigger, a few
   milliseconds per division, probe on the raw switch contact.
   Press once and count the edges. Then probe the debounced
   output and watch the same press produce exactly one. This is
   the measurement the whole debouncing discussion rests on, and
   no meter can show it.
4. **The 555 (Chapter 11).** Channel 1 on the output, channel 2
   on the timing capacitor. The capacitor's exponential charge
   and discharge between the 1/3 and 2/3 thresholds, and the
   output flipping at each crossing, is the entire theory of the
   chapter in one picture.
5. **A counter dividing (Chapter 10).** Clock on channel 1, a
   counter output on channel 2. Division ratios, duty cycle and
   the ripple counter's staggered edges are all directly
   countable, and two channels make "which edge caused which"
   a look instead of an argument.
6. **The module clock's STEP burst (Chapter 12).** Single trigger
   on the clock output, press STEP, and count the pulses in the
   burst. The firmware contract — exactly N pulses, parked LOW
   afterwards — becomes something you can verify rather than
   believe.

And one negative example, deliberately: the carry delay in
Chapter 9 and the crystal drive level in Chapter 11 stay
unmeasurable on this class of scope, for the bandwidth and
loading reasons above. Knowing what your instrument cannot show
is part of using it.

## Saving captures

A USB scope's quiet superpower is that every waveform is already
a file. Save captures as images for notes and questions, and as
CSV when you want the numbers. Name them for the circuit and the
node, not the date — `ch07-bounce-raw.png` will still mean
something in a year. When a build misbehaves and you ask for
help, a capture of the clock and the misbehaving output together
is worth a page of description.

## Where this leads

A USB scope is a starting point, not a destination. The usual
next steps, in the order builders tend to want them, are a bench
scope with real knobs and hardware triggering, and a logic
analyser for watching many digital lines at once — the tool for
buses and protocols, where a scope's two analogue channels run
out. Neither is needed for this book. What transfers to all of
them is everything above: grounding discipline, probe craft,
trigger thinking, and suspicion of a too-pretty picture.

## References

- OpenHantek6022 project — the open-source software used here,
  including its user manual and its notes on sample-rate limits.
  <https://github.com/OpenHantek/OpenHantek6022>
- sigrok wiki, "Hantek 6022BE" — hardware details and
  specifications for the worked-example scope.
  <https://sigrok.org/wiki/Hantek_6022BE>
- SparkFun, "How to Use an Oscilloscope" — a general beginner
  tutorial covering probing and grounding.
  <https://learn.sparkfun.com/tutorials/how-to-use-an-oscilloscope/using-an-oscilloscope>
