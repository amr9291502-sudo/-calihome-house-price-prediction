"""Interactive California Housing map view."""
import streamlit as st
import plotly.express as px


def render_market_map(df, target, money_from_target, hero, section, metric):
    hero("CALIFORNIA · GEOSPATIAL INTELLIGENCE", "Explore the housing market on a map.",
         "Filter real California Housing observations and explore value patterns with interactive map and density layers.")
    dark_mode = st.session_state.get("calihome_dark_mode", False)
    chart_template = "plotly_dark" if dark_mode else "plotly_white"
    map_style = "carto-darkmatter" if dark_mode else "open-street-map"
    a,b,c=st.columns(3)
    with a: metric("Mapped observations",f"{len(df):,}","California Housing dataset")
    with b: metric("Average median value",money_from_target(df[target].mean()),"Historical dataset average")
    with c: metric("Geographic coverage","California","Latitude & longitude from source data")

    section("Refine the map","Filters update both map views and summary metrics.")
    f1,f2,f3=st.columns(3)
    vmin,vmax=float(df[target].min()),float(df[target].max())
    imin,imax=float(df["MedInc"].min()),float(df["MedInc"].max())
    with f1:
        vr=st.slider("Median house value range (× $100,000)",vmin,vmax,(vmin,vmax),step=0.1)
    with f2:
        ir=st.slider("Median income range",imin,imax,(imin,imax),step=0.1,
                     help="Income is recorded in tens of thousands of dollars.")
    with f3:
        choice=st.selectbox("Color points by",["House value","Median income","House age"])
    filtered=df[df[target].between(*vr)&df["MedInc"].between(*ir)].copy()
    if filtered.empty:
        st.warning("No observations match these filters. Expand the ranges to see the map.")
        return
    x,y,z=st.columns(3)
    with x: metric("Matching records",f"{len(filtered):,}",f"{len(filtered)/len(df):.1%} of dataset")
    with y: metric("Filtered average value",money_from_target(filtered[target].mean()),"Mean target value")
    with z: metric("Median household income",f"${filtered['MedInc'].median()*10000:,.0f}","Converted from dataset units")
    col={"House value":target,"Median income":"MedInc","House age":"HouseAge"}[choice]
    label={"House value":"Median value (× $100,000)","Median income":"Median income (× $10,000)","House age":"Median house age (years)"}[choice]
    points_tab,density_tab=st.tabs(["Property locations","Market density"])
    with points_tab:
        st.caption("Each point represents a California block group. Zoom, pan, and hover to inspect neighborhood characteristics.")
        options=sorted(set(min(n,len(filtered)) for n in [1000,3000,6000,9000,12000]))
        limit=st.select_slider("Map detail",options=options,value=min(6000,len(filtered)))
        points=filtered.sample(n=limit,random_state=42) if len(filtered)>limit else filtered
        points["Block group row"]=points.index.astype(str)
        fig=px.scatter_mapbox(points,lat="Latitude",lon="Longitude",color=col,
            color_continuous_scale="Viridis",opacity=.72,hover_name="Block group row",
            hover_data={"Latitude":":.3f","Longitude":":.3f",target:":.3f","MedInc":":.2f",
                        "HouseAge":":.0f","AveRooms":":.1f","Population":":,.0f"},
            zoom=4.2,center={"lat":37.2,"lon":-119.5},mapbox_style=map_style,height=610)
        fig.update_layout(template=chart_template,margin=dict(l=0,r=0,t=8,b=0),coloraxis_colorbar=dict(title=label))
        st.plotly_chart(fig,use_container_width=True,config={"scrollZoom":True,"displaylogo":False})
        st.caption("Points are sampled for browser performance; summary cards use all filtered observations.")
    with density_tab:
        st.caption("Density highlights the spatial distribution of observations, not transaction volume or population.")
        fig=px.density_mapbox(filtered,lat="Latitude",lon="Longitude",z=target,radius=13,
            center={"lat":37.2,"lon":-119.5},zoom=4.2,mapbox_style=map_style,
            color_continuous_scale="Plasma",height=610,hover_data={"MedInc":":.2f","HouseAge":":.0f"})
        fig.update_layout(template=chart_template,margin=dict(l=0,r=0,t=8,b=0))
        st.plotly_chart(fig,use_container_width=True,config={"scrollZoom":True,"displaylogo":False})
    section("Filtered area snapshot")
    cols=["MedInc","HouseAge","AveRooms","AveBedrms","Population","AveOccup",target]
    stats=filtered[cols].describe().loc[["mean","50%","min","max"]].rename(
        index={"mean":"Average","50%":"Median","min":"Minimum","max":"Maximum"})
    st.dataframe(stats.style.format("{:.3f}"),use_container_width=True)
    st.download_button("Download filtered map data (CSV)",filtered.to_csv(index=False).encode("utf-8"),
        file_name="calihome_filtered_map_data.csv",mime="text/csv")
    st.info("This map uses the historical California Housing dataset. It does not show live listings, current asking prices, or verified parcel boundaries. Values are block-group medians, not individual property valuations.")
