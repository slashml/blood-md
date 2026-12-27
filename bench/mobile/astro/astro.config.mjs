import { defineConfig } from 'astro/config'
import starlight from '@astrojs/starlight'
export default defineConfig({
 site:"https://slashml.github.io", base:"/blood-web/astro",
 integrations: [starlight({
   title:'Blood Web', logo:{src:'./src/assets/drop.png'}, favicon:'/brand/drop.png',
   customCss:['./src/blood.css'],
   sidebar:[
    {label:'Start here',items:['introduction','getting-started','templates','self-hosting']},
    {label:'Reference',items:['http-reference']},
    {label:'Performance',items:['benchmarks']}
   ],
   social:[{icon:'github',label:'GitHub',href:'https://github.com/slashml/blood-web'}]
 })]
})
