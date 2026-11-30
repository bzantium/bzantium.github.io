---
title: google-smi and tpustat
slug: google-smi
description: Command-line monitors for Cloud TPUs, in the style of nvidia-smi and gpustat.
related:
  - { label: "google-smi on PyPI", url: "https://pypi.org/project/google-smi/" }
  - { label: "tpustat on PyPI", url: "https://pypi.org/project/tpustat/" }
---

On GPUs, `nvidia-smi` and `gpustat` give a quick look at what each device is doing. These are the same two tools for Cloud TPUs: `google-smi` prints the full status table, and `tpustat` builds a compact view on top of it. Both install with pip and need Python 3.10 or newer.

## google-smi

```bash
pip install google-smi
google-smi            # one snapshot
google-smi -i 1       # refresh every second
google-smi --json     # machine-readable output
```

Output on an idle TPU v6e-8 VM (tap to open full size):

<a href="/img/projects/google-smi-output.png"><img src="/img/projects/google-smi-output.png" width="1687" height="1152" loading="lazy" alt="google-smi output on an idle TPU v6e-8 VM: a table of eight TPU v6e chips with NUMA node, HBM usage of 0 of 32768 MiB and 0.0% utilization each, and an empty process list"></a>

For each TPU chip on the VM, `google-smi` shows HBM usage, TPU utilization, NUMA node and the processes using it, with `-d` adding the PCI bus, IOMMU group and PCIe link.

- **Finding the chips.** It scans the PCI devices in sysfs for Google's vendor ID and maps device IDs to TPU generations: v2, v3, v4, v5e, v5p, v6e and 7x, each with its HBM size.
- **Reading the metrics.** HBM usage and duty cycle come from the TPU runtime's metrics service, over gRPC on the VM.
- **Finding the processes.** It looks through each process's open files for the TPU device nodes (`/dev/vfio/N` on newer generations, `/dev/accelN` on older ones), so it can tell which program holds which chip.
- **Watch mode** redraws in place on a terminal and prints a new snapshot each interval otherwise.

## tpustat

```bash
pip install tpustat
tpustat               # one line per chip
tpustat -a            # add command, user and PID
tpustat -i 0.5        # refresh every half second
```

On another v6e-8 VM, with a job holding about 22 GB of HBM on every chip (a separate capture, so the numbers differ from the table above):

<a href="/img/projects/tpustat-preview.png"><img src="/img/projects/tpustat-preview.png" width="1352" height="328" loading="lazy" alt="tpustat output on a TPU v6e-8 VM: one line per chip with 0.0% utilization, 21974 of 31995 MiB HBM used and the python process holding it"></a>

`tpustat` does for `google-smi` what `gpustat` does for `nvidia-smi`: it turns the full table into one colored line per chip. It reads from the `google_smi` Python package, or falls back to `google-smi --json`, and adds the user and command line of each process. It can also print JSON, filter by chip, and generate shell completions for bash and zsh.

## License

`google-smi` is Apache 2.0 and `tpustat` is MIT.
