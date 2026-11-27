function export_spatial(root, outfile, spmdir)
% External reference calls only. Mask stencils are explicit shared inputs.
addpath(spmdir,'-begin');
spm_get_defaults('stats.rft.nonstat',false);
cases=jsondecode(fileread(fullfile(root,'cases.json')));
results=struct([]);
for i=1:numel(cases.geometry)
    c=cases.geometry(i);
    V=spm_vol(fullfile(root,c.mask));
    results(i).id=c.id;
    results(i).resels=spm_resels_vol(V,c.fwhm(:)');
end
estimates=struct([]);
for i=1:numel(cases.residuals)
    c=cases.residuals(i);
    V=spm_vol(fullfile(root,c.standardized));
    V=V(1:c.supplied_volumes);
    VM=spm_vol(fullfile(root,c.anchors));
    [fwhm,~,~]=spm_est_smoothness(V,VM,[c.n_observations,c.residual_df]);
    R=spm_resels_vol(spm_vol(fullfile(root,c.mask)),fwhm);
    estimates(i).id=c.id;
    estimates(i).fwhm_vox=fwhm;
    estimates(i).resels=R;
    estimates(i).threshold_z=spm_uc_RF(.05,[1,0],'Z',R(:)',1);
    estimates(i).threshold_t=spm_uc_RF(.05,[1,30],'T',R(:)',1);
end
out.geometry=results;out.residuals=estimates;
out.matlab_version=version;
out.spm_contents=fileread(fullfile(spmdir,'Contents.m'));
fid=fopen(outfile,'w');assert(fid>=0);cleanup=onCleanup(@() fclose(fid));
fprintf(fid,'%s',jsonencode(out));
end
