import re
import subprocess
from pathlib import Path

from redun import File, task

redun_namespace = "variant_hw.pipeline"


def run_cmd(cmd: str, log_file: str) -> None:
    Path(log_file).parent.mkdir(parents=True, exist_ok=True)

    with open(log_file, "w", encoding="utf-8") as log:
        subprocess.run(
            cmd,
            shell=True,
            check=True,
            stdout=log,
            stderr=subprocess.STDOUT,
        )


@task()
def run_fastqc(r1: str, r2: str, out_dir: str) -> str:
    Path(out_dir).mkdir(parents=True, exist_ok=True)

    run_cmd(
        f"fastqc {r1} {r2} -o {out_dir}",
        "../logs/redun_fastqc.log",
    )

    return out_dir


@task()
def run_bwa_mem(ref: str, r1: str, r2: str, sam_out: str) -> File:
    Path(sam_out).parent.mkdir(parents=True, exist_ok=True)

    run_cmd(
        f"bwa mem {ref} {r1} {r2} > {sam_out}",
        "../logs/redun_bwa_mem.log",
    )

    return File(sam_out)


@task()
def sam_to_bam(sam_file: File, bam_out: str) -> File:
    Path(bam_out).parent.mkdir(parents=True, exist_ok=True)

    run_cmd(
        f"samtools view -Sb {sam_file.path} > {bam_out}",
        "../logs/redun_samtools_view.log",
    )

    return File(bam_out)


@task()
def run_flagstat(bam_file: File, flagstat_out: str) -> File:
    Path(flagstat_out).parent.mkdir(parents=True, exist_ok=True)

    run_cmd(
        f"samtools flagstat {bam_file.path} > {flagstat_out}",
        "../logs/redun_flagstat.log",
    )

    return File(flagstat_out)


@task()
def parse_flagstat(flagstat_file: File) -> float:
    text = Path(flagstat_file.path).read_text(encoding="utf-8")

    match = re.search(r"mapped\s+\(([\d.]+)%", text)
    if not match:
        raise ValueError("Could not find mapped percent in flagstat file")

    return float(match.group(1))


@task()
def write_mapping_decision(mapped_percent: float, sample: str, out_file: str) -> File:
    Path(out_file).parent.mkdir(parents=True, exist_ok=True)

    if mapped_percent > 90:
        decision = "OK"
        finished = "Finished"
        text = (
            f"sample={sample}\n"
            f"mapped_percent={mapped_percent}\n"
            f"{decision}\n"
            f"{finished}\n"
        )
        Path(out_file).write_text(text, encoding="utf-8")
        return File(out_file)

    decision = "not OK"
    text = (
        f"sample={sample}\n"
        f"mapped_percent={mapped_percent}\n"
        f"{decision}\n"
    )
    Path(out_file).write_text(text, encoding="utf-8")

    raise ValueError(f"Mapping quality is below threshold: {mapped_percent}%")


@task()
def sort_bam(bam_file: File, sorted_bam_out: str, decision_file: File) -> File:
    Path(sorted_bam_out).parent.mkdir(parents=True, exist_ok=True)

    run_cmd(
        f"samtools sort {bam_file.path} -o {sorted_bam_out}",
        "../logs/redun_samtools_sort.log",
    )

    run_cmd(
        f"samtools index {sorted_bam_out}",
        "../logs/redun_samtools_index.log",
    )

    return File(sorted_bam_out)


@task()
def call_variants(ref: str, sorted_bam_file: File, vcf_out: str) -> File:
    Path(vcf_out).parent.mkdir(parents=True, exist_ok=True)

    run_cmd(
        f"freebayes -f {ref} {sorted_bam_file.path} > {vcf_out}",
        "../logs/redun_freebayes.log",
    )

    return File(vcf_out)


@task()
def main(
    sample: str = "SRR001666",
    ref: str = "../data/ref/ecoli.fa",
    r1: str = "../data/raw/SRR001666_1.fastq.gz",
    r2: str = "../data/raw/SRR001666_2.fastq.gz",
) -> dict:
    fastqc_dir = "../results/fastqc"

    sam_out = f"../results/{sample}.redun.sam"
    bam_out = f"../results/{sample}.redun.bam"
    flagstat_out = f"../results/{sample}.redun.flagstat.txt"
    mapping_out = "../results/redun_mapping_quality.txt"
    sorted_bam_out = f"../results/{sample}.redun.sorted.bam"
    vcf_out = f"../results/{sample}.redun.vcf"

    fastqc_result = run_fastqc(r1, r2, fastqc_dir)
    sam_file = run_bwa_mem(ref, r1, r2, sam_out)
    bam_file = sam_to_bam(sam_file, bam_out)
    flagstat_file = run_flagstat(bam_file, flagstat_out)
    mapped_percent = parse_flagstat(flagstat_file)
    decision_file = write_mapping_decision(mapped_percent, sample, mapping_out)
    sorted_bam_file = sort_bam(bam_file, sorted_bam_out, decision_file)
    vcf_file = call_variants(ref, sorted_bam_file, vcf_out)

    return {
        "fastqc_dir": fastqc_result,
        "sam": sam_file,
        "bam": bam_file,
        "flagstat": flagstat_file,
        "mapped_percent": mapped_percent,
        "decision": decision_file,
        "sorted_bam": sorted_bam_file,
        "vcf": vcf_file,
    }
