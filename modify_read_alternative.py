#!/usr/bin/env python

#Reads a bam file from stdin and modifies reads that overlap with a set of biallelic SNPs to carry the other allele, outputs SAM to stdin
#takes a SNPlist (columns: chr, bp, ref_allele, alt_allele) as argument
#samtools calmd $originalbam /proj/sllstore2017020/private/ref_seqs/hs37d5.fa | ./modify_read_alternative.py SGDP.snplist.txt | samtools view -b -u - > modified.bam


import sys,re

from bisect import bisect_right

ref_dict={}
alt_dict={}

for c in xrange(1,23):
	ref_dict[c]={}
	alt_dict[c]={}

snpfile=open(sys.argv[1])
for l in snpfile:
	split=l.split()
	ref_dict[int(split[0])][int(split[1])]=split[2]
	alt_dict[int(split[0])][int(split[1])]=split[3]
snpfile.close()

key_dict={}

for c in xrange(1,23):
	keys=ref_dict[c].keys()
	keys.sort()
	key_dict[c]=keys
		

for l in sys.stdin:
	if l[0] == '@':
		print l.rstrip()
		continue
	split=l.rstrip().split('\t')
	read=split[9]
	readlen=len(read)
	ch=int(split[2])
	bp=int(split[3])

	md=l.split('MD:Z:')[1].split('\t')[0]
	if md.find('^')>0:
		continue
	matches=re.split('\D+',md)
	mismatches=re.split('\d+',md)
	s=md
	ref=''
	i=0
	while len(s)!=0:
		i=len(ref)
		if re.findall('\A\D+',s):
			x=re.findall('\A\D+',s)[0]
			ref+=x
			s=re.sub('\A\D+','',s)
				
		elif re.findall('\A\d+',s):
			x=int(re.findall('\A\d+',s)[0])
			s=re.sub('\A\d+','',s)
			ref+=read[i:(i+x)]


	if len(ref)==len(read):

		start=bp
		end=bp+readlen
		keys=key_dict[ch]
		read=list(read)
		index=bisect_right(keys,start)-1

		for i in xrange(index,len(keys)):
			k=keys[i]
			if k<start:
				continue
			elif k>=start and k<end:
				snp_index=k-start		
				if read[snp_index]==ref_dict[ch][k]:
					read[snp_index]=alt_dict[ch][k]
				elif read[snp_index]==alt_dict[ch][k]:
					read[snp_index]=ref_dict[ch][k]
							
			elif k>end:
				break
		split[9]=''.join(read)
		print '\t'.join(split)
