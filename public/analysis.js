import { apiError, language, t } from './i18n.js';
const $=id=>document.getElementById(id);
const params=new URLSearchParams(location.search);
const run=params.get('run'),sequence=Number(params.get('result'));
let destination;
let available=false,busy=false;

async function requestAnalysis(generate) {
  const response=await fetch(`/api/jobs/${encodeURIComponent(run)}/analysis`,{
    method:'POST',headers:{'Content-Type':'application/json'},
    body:JSON.stringify({sequence,generate,language,destination}),
  });
  let data;
  try{data=await response.json();}
  catch{throw new Error(t('analysis.aiAnalysisReturnedAnInvalidResponseHTTP', { status: response.status }));}
  if(!response.ok)throw new Error(data.error || t('analysis.aiAnalysisFailedHTTP', { status: response.status }));
  return data;
}
function showError(error) {
  $('analysis-status').textContent=apiError(error.message);
  $('analysis-status').className='error-message';
}
function renderAnalysisMetadata(metadata) {
  const usage=metadata.usage || {};
  const created=typeof metadata.createdAt==='number'?new Date(metadata.createdAt*1000):typeof metadata.createdAt==="string"?new Date(metadata.createdAt):null;
  const fields=[
    [t('ai.provider'),metadata.provider],[t('ai.alias'),metadata.alias],
    [t('common.requestedModel'),metadata.requestedModel],[t('analysis.responseModel'),metadata.model],
    [t('analysis.responseStatus'),metadata.status],
    [t('analysis.requestDuration'),Number.isFinite(metadata.elapsedMs)?`${(metadata.elapsedMs/1000).toFixed(2)} s (${metadata.elapsedMs} ms)`:null],
    [t('analysis.inputTokens'),usage.input_tokens],[t('analysis.outputTokens'),usage.output_tokens],[t('analysis.totalTokens'),usage.total_tokens],
    [t('analysis.cachedInputTokens'),usage.input_tokens_details?.cached_tokens],
    [t('analysis.reasoningTokens'),usage.output_tokens_details?.reasoning_tokens],
    [t('analysis.serviceTier'),metadata.serviceTier],[t('analysis.responseID'),metadata.responseId],[t('analysis.requestID'),metadata.requestId],
    [t('analysis.createdAtUTC'),created && Number.isFinite(created.getTime())?created.toISOString():null],
  ];
  const list=$('analysis-metadata-values');list.replaceChildren();
  for(const [label,value] of fields){
    const item=document.createElement('div'),term=document.createElement('dt'),description=document.createElement('dd');
    term.textContent=label;description.textContent=value===undefined || value===null || value===''?t('analysis.notReported'):String(value);
    item.append(term,description);list.append(item);
  }
  $('analysis-metadata').hidden=false;
}
async function handleAnalyze() {
  if(busy || !available)return;
  busy=true;$('analyze').disabled=true;
  $('analysis-status').className='';$('analysis-status').textContent=t('analysis.analyzing');
  $('analysis-content').textContent='';$('analysis-metadata').hidden=true;
  $('analysis-metadata-values').replaceChildren();
  try {
    const data=await requestAnalysis(true);
    $('analysis-content').textContent=data.analysis;
    renderAnalysisMetadata(data.metadata);
    $('analysis-status').textContent=t('analysis.analysisComplete');
  }catch(error){showError(error);}
  finally{busy=false;$('analyze').disabled=!available;}
}
$('analyze').onclick=handleAnalyze;
$('close-analysis').onclick=()=>globalThis.close();
async function handleLoadAnalysis() {
  try {
    if(!run || !/^[a-f0-9]{32}$/.test(run) || !Number.isSafeInteger(sequence) || sequence<1)throw new Error(t('analysis.selectASavedResultFromDeciFlow'));
    const data=await requestAnalysis(false);
    destination=data.configuration;
    if(location.hash && decodeURIComponent(location.hash.slice(1))!==JSON.stringify(destination)){
      throw new Error(t('ai.reopen'));
    }
    available=destination.available;
    $('analysis-destination').textContent=[destination.alias || destination.provider,destination.model,destination.endpoint,
      t('ai.charges'),t('analysis.repeatRequest')].join(' · ');
    $('identity').textContent=t('analysis.resultRun', { number: data.resultNumber, runId: run });
    $('analysis-input').textContent=data.context.input;
    $('analysis-input-section').hidden=false;
    const {input,...context}=data.context;
    $('analysis-context').textContent=JSON.stringify(context,null,2);
    $('analysis-evidence').hidden=false;
    if(!available)throw new Error(t('results.analysisUnavailable'));
    await handleAnalyze();
  }catch(error){showError(error);}
}
handleLoadAnalysis();
