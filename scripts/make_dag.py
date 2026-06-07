from pathlib import Path

DOT = """
digraph variant_calling_pipeline {
    rankdir=LR;

    node [shape=box];

    fastq [label="FASTQ paired-end reads"];
    fastqc [label="FastQC"];
    qc_report [label="QC reports"];

    ref [label="Reference genome"];
    ref_index [label="BWA index"];

    bwa [label="bwa mem"];
    sam [label="SAM"];
    view [label="samtools view"];
    bam [label="BAM"];

    flagstat [label="samtools flagstat"];
    parse [label="Parse % mapped"];
    decision [shape=diamond, label="% mapped > 90?"];

    not_ok [label="Write not OK"];

    sort [label="samtools sort + index"];
    sorted_bam [label="sorted BAM"];

    freebayes [label="freebayes"];
    vcf [label="VCF"];
    finished [label="Write OK / Finished"];

    fastq -> fastqc;
    fastqc -> qc_report;

    ref -> ref_index;
    ref_index -> bwa;
    fastq -> bwa;

    bwa -> sam;
    sam -> view;
    view -> bam;

    bam -> flagstat;
    flagstat -> parse;
    parse -> decision;

    decision -> not_ok [label="No"];
    decision -> sort [label="Yes"];

    bam -> sort;
    sort -> sorted_bam;
    ref -> freebayes;
    sorted_bam -> freebayes;
    freebayes -> vcf;
    vcf -> finished;
}
"""

Path("docs").mkdir(exist_ok=True)
Path("docs/dag.dot").write_text(DOT.strip() + "\n", encoding="utf-8")
