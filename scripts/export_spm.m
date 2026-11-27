function export_spm(casefile, outfile, spmdir)
% Same explicit inputs as Python; no fitting, image IO, or GUI.
addpath(spmdir, '-begin');
assert(strcmp(fileparts(which('spm_P_RF')),spmdir), 'Unexpected SPM path');
cases = jsondecode(fileread(casefile));
results = struct([]);
for i=1:numel(cases)
    c=cases(i); R=c.resels(:)'; df=[1 c.df];
    rho=spm_ECdensity(c.stat,c.u,df); rho=rho(:)'; D=find(R,1,'last');
    used=max(rho(1:D),eps); contributions=R(1:D).*used;
    [prf,~,expected_ec]=spm_P_RF(1,0,c.u,df,c.stat,R,1);
    assert(abs(expected_ec-sum(contributions)) <= 1e-10*max(1,abs(expected_ec)));
    pb=spm_P_Bonf(c.u,df,c.stat,c.voxels,1);
    pf=spm_P(1,0,c.u,df,c.stat,R,1,c.voxels);
    urf=spm_uc_RF(c.alpha,df,c.stat,R,1);
    ub=spm_uc_Bonf(c.alpha,df,c.stat,c.voxels,1);
    uf=spm_uc(c.alpha,df,c.stat,R,1,c.voxels);
    results(i).id=c.id;
    results(i).ec_raw=rho;
    results(i).ec_used=used;
    results(i).contributions=contributions;
    results(i).expected_ec=expected_ec;
    results(i).p_rft=prf;
    results(i).p_bonferroni=pb;
    results(i).p_fwe=pf;
    results(i).threshold_rft=urf;
    results(i).threshold_bonferroni=ub;
    results(i).threshold=uf;
end
out.matlab_version=version;
out.spm_contents=fileread(fullfile(spmdir,'Contents.m'));
out.spm_path=spmdir;
out.results=results;
fid=fopen(outfile,'w'); assert(fid>=0); cleanup=onCleanup(@() fclose(fid));
fprintf(fid,'%s',jsonencode(out));
end
